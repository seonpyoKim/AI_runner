use timing_sim::{Action, Condition::*, HZ, Simulator, Timing, Trial};

fn model(rest_ms: f64) -> Simulator {
    Simulator::new(Timing {
        cruise_ms: 2000.,
        rest_ms,
        air_ms: 600.,
    })
    .unwrap()
}

#[test]
fn deterministic_replay_and_exact_boundaries() {
    let mut sim = model(2500.);
    for (condition, segment_ms, air_ms) in [
        (Rest, Some(2500.), None),
        (Cruise, Some(2000.), None),
        (StandingJump, None, Some(600.)),
        (RunningJump, Some(2000.), Some(600.)),
    ] {
        let trial = || Trial {
            id: "t".into(),
            condition,
            jump_at_ms: (condition == RunningJump).then_some(500.),
        };
        let a = sim.replay(trial()).unwrap();
        assert_eq!(a, sim.replay(trial()).unwrap());
        assert_eq!((a.segment_ms, a.air_ms), (segment_ms, air_ms));
        assert_eq!(
            (a.takeoffs, a.landings),
            if air_ms.is_some() { (1, 1) } else { (0, 0) }
        );
    }
}

#[test]
fn held_jump_and_second_airborne_press_never_retrigger() {
    let mut sim = model(2500.);
    let mut counts = (0, 0);
    for i in 0..HZ {
        let e = sim.step(Action {
            jump: i != 4,
            forward: false,
        });
        counts.0 += u32::from(e.takeoff);
        counts.1 += u32::from(e.landed);
    }
    assert_eq!(counts, (1, 1));
    assert_eq!(sim.state().position, 0.0);
    sim.reset(false);
    assert!(
        sim.step(Action {
            jump: true,
            forward: false
        })
        .takeoff
    );
}

#[test]
fn ramp_integrates_before_and_after_reaching_cap() {
    for rest in [2000., 2001., 3000., 4000., 5000.] {
        let p = model(rest)
            .replay(Trial {
                id: "x".into(),
                condition: Rest,
                jump_at_ms: None,
            })
            .unwrap();
        assert!((p.segment_ms.unwrap() - rest).abs() < 1000. / HZ as f64);
    }
}

#[test]
fn reject_invalid_models_and_observation_leaks() {
    for rest_ms in [f64::NAN, 1., 1500., 60001.] {
        assert!(
            Simulator::new(Timing {
                rest_ms,
                cruise_ms: 2000.,
                air_ms: 600.
            })
            .is_err()
        );
    }
    assert!(
        serde_json::from_str::<Trial>(r#"{"id":"t","condition":"rest","segment_ms":2000}"#)
            .is_err()
    );
    assert!(
        model(2500.)
            .replay(Trial {
                id: "x".into(),
                condition: RunningJump,
                jump_at_ms: None
            })
            .is_err()
    );
}
