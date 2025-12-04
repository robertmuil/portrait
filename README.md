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
`uvx ~/git/pythinfer query queries/rlm/q_rowans_guardians.rq

### Why not `riot`?
Note that providing multiple data files to `riot` does *not* merge them as graphs in the result - they are each processed separately and then just appended to the output, meaning duplication of prefixes and misordering of triples. Also probably means that the application of inference is incomplete.

