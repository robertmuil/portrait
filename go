#!/usr/bin/env bash

# Script just runs the basic queries against the data and ontology.

# TODO: first run inference over the ontology and data, then run the queries.
# Usage: ./go.sh
# Ensure the script is run from the root directory of the project
SCRIPT_DIR=$(dirname "$(realpath "$0")")
cd "$SCRIPT_DIR" || exit 1

# Run inference
echo "Running inference over the ontology and data..."
riot --rdfs=models/portrait_ontology.ttl --out=ttl data/rlm/skeleton.ttl data/rlm/testing-*.ttl > inferred.ttl

# Run the queries
arq --data=inferred.ttl --query=queries/rlm/q_rowans_guardians.rq