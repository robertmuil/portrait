# A Portrait of the Artist as a Set of Logical Statements

For design and broader project scope:
See logseq://graph/rlmnotes?page=project%2FA%20Portrait%20of%20the%20Artist%20as%20a%20Set%20of%20Logical%20Statements
See /home/robert/GDrive-robertmuil/Personal/notes/rlmnotes/pages/project%2FA Portrait of the Artist as a Set of Logical Statements.md

## Source Tracing

TODO

## Merging and Inference

Use [`pythinfer`](https://github.com/robertmuil/pythinfer) to merge and run inference.

`pythinfer` uses a yaml project file, and an example is established here.

To use:
`cd data/eg0-dog && uvx ~/git/pythinfer query queries/q_test.rq

### Why not `riot`?

Note that providing multiple data files to `riot` does *not* merge them as graphs in the result - they are each processed separately and then just appended to the output, meaning duplication of prefixes and misordering of triples. Also probably means that the application of inference is incomplete.

## Modeling Patterns

### Guardianship

A guardianship lasts until certain criteria are met. We can encode those criteria as events in time, which the guardianship is either `time:before` or `time:after` depending on whether they are preconditions or conditions for ending.

In the below, `G` represents a guardianship and `E` represents an event.

#### Preconditions

If `G time:after E` and `E` has NOT occurred, then `G` is NOT active.
Therefore, for a guardianship to be active, all the events which it is `time:after` must have occurred.

So, if `G time:after E1, E2, E3`, then `G` can be considered active when *all* of `E1`, `E2`, and `E3` have occurred.

#### Ending conditions

If `G time:before E` and `E` has now occurred, that guardianship is NO LONGER active.

So, if `G time:before E1, E2, E3`, and *one* of the events has occurred, `G` must no longer be considered active.

#### Uniqueness

For a given person, only 1 guardianship can be active at any one time.

However, a single guardianship object can represent guardianship of more than one person, to represent that all children are likely to be handled with the same logic.


## Tasks

1. incorporate Person ontology: [semiceu.github.io/Core-Person-Vocabulary/releases/w3c](https://semiceu.github.io/Core-Person-Vocabulary/releases/w3c/)
2.
