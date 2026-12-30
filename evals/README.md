# Test projects

Each folder is one case for `claude plugin eval`:

- `project/` is what the agent sees, copied into an empty workspace
- `prompt.md` is the request, identical with and without the plugin
- `graders/` holds the expected answer. The agent cannot read it.

The projects, companies and data are invented for testing. `make_data.py`, where present, generates the data with a fixed seed.

Run one case without the comparison run:

    claude plugin eval . --case request-routing --runs 1 --ablation none --scaffold \
      --allow-tools Bash Write WebSearch WebFetch
