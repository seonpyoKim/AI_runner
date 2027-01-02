//! Independent timing model. Distance is measured in reference segments.
use serde::{Deserialize, Serialize};

pub const HZ: u32 = 120;
const DT: f64 = 1.0 / HZ as f64;
const MAX_TICKS: u32 = 60 * HZ;
fn ticks(ms: f64) -> u32 {
    (ms * HZ as f64 / 1000.0).round() as u32
}
fn milliseconds(tick: u32) -> f64 {
    tick as f64 * 1000.0 / HZ as f64
}

#[derive(Clone, Copy, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Timing {
    pub cruise_ms: f64,
    pub rest_ms: f64,
    pub air_ms: f64,
}

#[derive(Clone, Copy, Debug, Deserialize, Serialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Condition {
    Rest,
    Cruise,
    StandingJump,
    RunningJump,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Trial {
    pub id: String,
    pub condition: Condition,
    pub jump_at_ms: Option<f64>,
}

#[derive(Debug, PartialEq, Serialize)]
pub struct Prediction {
    pub id: String,
    pub condition: Condition,
    pub segment_ms: Option<f64>,
    pub air_ms: Option<f64>,
    pub takeoffs: u32,
    pub landings: u32,
}

#[derive(Default, Copy, Clone, Debug)]
pub struct Action {
    pub forward: bool,
    pub jump: bool,
}

#[derive(Default, Copy, Clone, Debug, PartialEq)]
pub struct State {
    pub tick: u32,
    pub position: f64,
    pub speed: f64,
    pub airborne_ticks_left: u32,
}

#[derive(Default, Debug)]
pub struct Events {
    pub takeoff: bool,
    pub landed: bool,
    pub crossed: bool,
}

pub struct Simulator {
    cap: f64,
    ramp: f64,
    duration: u32,
    state: State,
    jump_held: bool,
}

impl Simulator {
    pub fn new(t: Timing) -> Result<Self, &'static str> {
        if ![t.cruise_ms, t.rest_ms, t.air_ms]
            .iter()
            .all(|x| (10.0..=60000.0).contains(x))
            || t.rest_ms < t.cruise_ms
        {
            return Err("expected 10..60000 ms and rest_ms >= cruise_ms");
        }
        let cruise = t.cruise_ms / 1000.0;
        let rest = t.rest_ms / 1000.0;
        // Integrate the speed ramp to one segment. The finish can precede the cap.
        let ramp = if rest <= 2.0 * cruise {
            2.0 * (rest - cruise)
        } else {
            rest * rest / (2.0 * cruise)
        };
        Ok(Self {
            cap: 1.0 / cruise,
            ramp,
            duration: ticks(t.air_ms),
            state: State::default(),
            jump_held: false,
        })
    }

    pub fn reset(&mut self, cruising: bool) {
        self.state = State {
            speed: if cruising { self.cap } else { 0.0 },
            ..State::default()
        };
        self.jump_held = false;
    }

    pub fn state(&self) -> State {
        self.state
    }

    pub fn step(&mut self, action: Action) -> Events {
        let s = &mut self.state;
        let takeoff = action.jump && !self.jump_held && s.airborne_ticks_left == 0;
        self.jump_held = action.jump;
        if takeoff {
            s.airborne_ticks_left = self.duration;
        }
        let landed = s.airborne_ticks_left == 1;
        s.airborne_ticks_left = s.airborne_ticks_left.saturating_sub(1);

        // Releasing forward is a stop command. Deceleration is outside this experiment.
        let before = s.position;
        if action.forward {
            let ramp_dt = (self.ramp * (1.0 - s.speed / self.cap)).clamp(0.0, DT);
            let next = if self.ramp == 0.0 {
                self.cap
            } else {
                (s.speed + ramp_dt * self.cap / self.ramp).min(self.cap)
            };
            s.position += ramp_dt * (s.speed + next) / 2.0 + (DT - ramp_dt) * self.cap;
            s.speed = next;
        } else {
            s.speed = 0.0;
        }
        s.tick += 1;
        let line = 1.0 - 1e-12;
        Events {
            takeoff,
            landed,
            crossed: before < line && s.position >= line,
        }
    }

    pub fn replay(&mut self, trial: Trial) -> Result<Prediction, &'static str> {
        use Condition::*;
        let c = trial.condition;
        if trial.id.trim().is_empty() {
            return Err("missing trial ID");
        }
        let when = match (c, trial.jump_at_ms) {
            (RunningJump, Some(ms)) if (0.0..60000.0).contains(&ms) => Some(ticks(ms)),
            (StandingJump, None) => Some(0),
            (Rest | Cruise, None) => None,
            _ => return Err("only a running jump requires jump_at_ms in [0,60000)"),
        };
        self.reset(matches!(c, Cruise | RunningJump));
        let mut out = Prediction {
            id: trial.id,
            condition: c,
            segment_ms: None,
            air_ms: None,
            takeoffs: 0,
            landings: 0,
        };
        for tick in 0..MAX_TICKS {
            let event = self.step(Action {
                forward: c != StandingJump,
                jump: Some(tick) == when,
            });
            if event.takeoff {
                out.takeoffs += 1;
            }
            if event.landed {
                out.landings += 1;
                out.air_ms = when.map(|start| milliseconds(tick + 1 - start));
            }
            if event.crossed {
                out.segment_ms = Some(milliseconds(tick + 1));
            }
            if (c == StandingJump || out.segment_ms.is_some())
                && (when.is_none() || out.air_ms.is_some())
            {
                return Ok(out);
            }
        }
        Err("trial exceeded the 60 s replay limit")
    }
}
