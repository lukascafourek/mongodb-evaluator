// Run a candidate parser on a set of BSON-encoded stage trees and emit the results as JSON.
use agg_ast::definitions::Stage;
use serde::Deserialize;
use serde_json::json;
use std::io;
use std::panic::{catch_unwind, set_hook, take_hook};

/// A single test case for a candidate parser.
#[derive(Deserialize)]
struct Case {
    case: String,
    stages: Vec<Vec<u8>>,
    expected: Option<usize>,
}

/// Emit the results of running a candidate parser on a set of BSON-encoded stage trees as JSON.
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let cases: Vec<Case> = serde_json::from_reader(io::stdin())?;
    for case in cases {
        let mut trees = Vec::new();
        for bytes in case.stages {
            // Report any panics that occur during parsing as a JSON error instead of crashing the program.
            let previous_hook = take_hook();
            set_hook(Box::new(|info| eprintln!("Caught agg-ast parser panic: {info}")));
            let result = catch_unwind(|| bson::from_slice::<Stage>(&bytes));
            set_hook(previous_hook);
            trees.push(match result {
                Ok(Ok(stage)) => json!({"tree": format!("{stage:?}")}),
                Ok(Err(error)) => json!({"error": error.to_string()}),
                Err(_) => json!({"error": "panic"}),
            });
        }
        println!("{}", json!({"case":case.case,"expected":case.expected,"stages":trees}));
    }
    Ok(())
}
