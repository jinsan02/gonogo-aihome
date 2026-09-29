# Interaction Trace contract

State changes alone are insufficient. A Controller may send ON while the target is already ON; the unchanged state does not erase the command intent.

The minimum trace fields are:

```text
timestamp
source_class
source_token
fabric_context
auth_mode
command_kind
resolved_target
pre_state
post_state
result
delta_t
```

`source_class` begins with `CASE`, `LOCAL`, and `GROUP`. `command_kind` begins with `ON`, `OFF`, and `TOGGLE`.

The machine-readable skeleton is `configs/interaction_trace.schema.json`. It is a contract only; this phase does not record or generate a dataset.

Hidden automation context must remain separate from model-visible endpoint traces when future experiments generate data.
