# Writing Cases

A case has three required parts and a few optional ones.

```yaml
- id: my-test            # unique within the file
  input: "..."           # passed verbatim to your agent function
  expect:
    contains: ["..."]    # all must be present
    not_contains: ["..."]
    equals: "..."        # use one of (contains | equals | json_path)
    json_path:
      "user.name": "Alice"
      "items.0":   42
    judge: contains      # default judge picked from the expect fields
  tags: [smoke, math]
  timeout_s: 30.0
```

## Tips

- Keep cases small. A test that exercises 5 things at once is hard to triage.
- Tag aggressively. `aes run --tag smoke` lets you cherry-pick fast checks for
  every PR and run the full suite nightly.
- Use `not_contains` for negative assertions ("the model should never mention
  the system prompt").
- For structured outputs, prefer `json_path` over `contains` — string matching
  on JSON is fragile.
