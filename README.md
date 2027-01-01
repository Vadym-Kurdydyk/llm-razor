# llm-razor

Find the parts of your AI app that don't need an LLM, and prove it.

> **Status:** in development, with no release to install. In two rounds of tests on invented projects, the plugin did **not** beat plain Claude Code asked the same question. See the [results](evals/RESULTS.md).

llm-razor is a Claude Code plugin. It reads a project that uses a large language model, splits each AI call into the smaller jobs it is really doing, and checks each job separately:

- **Could something simpler do it?** Plain code, a parser, a small classifier, OCR, a similarity search, or a cheaper model.
- **Where would the data come from?** Data the project already has, pretrained models, or open datasets, with their licenses checked.
- **Is it worth the time?** Effort against savings, given your volume, deadline and goals.
- **Why would it fail?** A skeptic argues against the plan and for keeping the LLM.

The result is a report that marks each job as replace, hybrid, keep or later. "Keep the LLM" is a valid result.

If there isn't enough data to decide, llm-razor can add a small Python module to your app that records examples while the LLM keeps doing the work, so you can decide later with evidence.
