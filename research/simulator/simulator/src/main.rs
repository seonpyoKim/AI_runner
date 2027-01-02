use std::{
    collections::HashSet,
    env, fs,
    io::{self, BufRead, Write},
};
use timing_sim::{Simulator, Trial};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<_> = env::args_os().collect();
    if args.len() != 4 || args[1] != "replay" {
        return Err("usage: timing-sim replay MODEL.json INPUTS.jsonl".into());
    }
    let mut sim = Simulator::new(serde_json::from_slice(&fs::read(&args[2])?)?)?;
    let mut ids = HashSet::new();
    let mut out = io::BufWriter::new(io::stdout().lock());
    for (i, line) in io::BufReader::new(fs::File::open(&args[3])?)
        .lines()
        .enumerate()
    {
        let trial: Trial =
            serde_json::from_str(&line?).map_err(|err| format!("line {}: {err}", i + 1))?;
        if !ids.insert(trial.id.clone()) {
            return Err("duplicate trial ID".into());
        }
        let prediction = sim
            .replay(trial)
            .map_err(|err| format!("line {}: {err}", i + 1))?;
        serde_json::to_writer(&mut out, &prediction)?;
        writeln!(out)?;
    }
    if ids.is_empty() {
        return Err("no trials".into());
    }
    out.flush()?;
    Ok(())
}
