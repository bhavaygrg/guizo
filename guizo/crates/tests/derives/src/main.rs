// Copyright 2026 Caio Figueirôa
// SPDX-License-Identifier: Apache-2.0
mod shapes;
use serde::{Deserialize, Serialize};
use shapes::{Problem, Shape};

/// A point.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
struct Point {
    x_one: i32,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    name: Option<String>,
    #[cfg(feature = "never")]
    gone: DoesNotExist,
    shapes: Vec<Shape>,
}

fn read(t: &str) -> Result<Point, Problem> {
    #[derive(Deserialize)]
    struct Shell { point: Point }
    let c: Shell = serde_json::from_str(t)?;
    if c.point.x_one < 0 { return Err(Problem::Negative { x: c.point.x_one }); }
    Ok(c.point)
}

fn main() {
    let p = read(r#"{"point":{"xOne":3,"shapes":[{"kind":"circle","radius":2.5},{"kind":"nothing"}]}}"#).unwrap();
    println!("{:?}\n{}", p, serde_json::to_string(&p).unwrap());
    for t in ["{", r#"{"point":{"xOne":-1,"shapes":[]}}"#, r#"{"point":{"xOne":1,"shapes":[],"y":0}}"#] {
        let e = read(t).unwrap_err();
        println!("{} / {}", e, std::error::Error::source(&e).is_some());
    }
}
