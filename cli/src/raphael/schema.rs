//! C1 read from the contract file itself, so the rules have one home.

use yaml_serde::Value;

const SCHEMA: &str = include_str!("../../../contracts/vault.schema.json");

pub struct Schema {
    pub required: Vec<String>,
    pub folders: Vec<String>,
    pub types: Vec<String>,
    pub sources: Vec<String>,
    pub checks: Vec<String>,
}

fn strings(v: Option<&Value>) -> Vec<String> {
    v.and_then(Value::as_sequence)
        .map(|s| {
            s.iter()
                .filter_map(|x| x.as_str().map(str::to_owned))
                .collect()
        })
        .unwrap_or_default()
}

impl Schema {
    pub fn load() -> Schema {
        // JSON is valid YAML, so the YAML parser reads the schema without another dependency.
        let v: Value =
            yaml_serde::from_str(SCHEMA).expect("contracts/vault.schema.json is valid JSON");
        let enum_of = |key: &str| strings(v["properties"][key].get("enum"));
        Schema {
            required: strings(v.get("required")),
            folders: strings(v.get("x-eden-folders")),
            types: enum_of("type"),
            sources: enum_of("source"),
            checks: enum_of("human_check"),
        }
    }
}
