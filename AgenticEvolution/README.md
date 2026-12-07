# Evolving communication networks for collective intelligence

A deliberately small scientific project for **ITI41225 — Complex Systems Modelling and Digital Evolution**, Alternative 4: Agentic AI Ecosystems.

**Question:** Can evolved communication networks improve collective information reconstruction among locally interacting LLM agents compared with a fixed ring under the same communication budget?

Six agents each receive one private travel-information fragment. Every round, they exchange bounded knowledge messages along an undirected network and consolidate their own state. A manually implemented evolutionary algorithm changes the six network edges between simulations. It never changes agents, prompts or model weights. Improvement is a hypothesis, not a promised outcome.

## Install

Use Python 3.12 or newer (NetworkX excludes Python 3.14.1). The recorded experiments were run with Python 3.14.6; exact tested direct dependency versions are in `requirements.txt`.

```bash
cd AgenticEvolution
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

This workspace's initial verification used the virtual environment at `../.venv`; either location works. There are only three external Python dependencies. CSV, HTTP, JSON and tests use the standard library.

Deterministic runs and unit tests require no Ollama installation. For actual LLM experiments, [install Ollama](https://ollama.com/download), start its local service, and install a small instruction-following model:

```bash
ollama serve                     # separate terminal; unnecessary if the Ollama app already serves
ollama pull qwen2.5:1.5b
ollama list
export OLLAMA_MODEL=qwen2.5:1.5b
```

The service defaults to `http://127.0.0.1:11434`; `OLLAMA_HOST` can change the loopback address/port. Remote services and commercial APIs are excluded. Set the same model and configuration throughout a comparison. The adapter calls Ollama's [chat endpoint](https://docs.ollama.com/api/chat) with a [structured output schema](https://docs.ollama.com/capabilities/structured-outputs).

## Run

From `AgenticEvolution/`, with the environment active:

```bash
python main.py --mode deterministic
python main.py --mode llm --model qwen2.5:1.5b
python main.py --mode evolve --profile smoke                 # actual LLM search
python main.py --mode evolve --profile smoke --agent-mode deterministic
python main.py --mode experiment --profile smoke --dry-run
python main.py --mode experiment --profile smoke --agent-mode deterministic
python main.py --mode experiment --profile smoke --deterministic-reference
python main.py --mode experiment --profile pilot
python main.py --mode experiment --profile research          # 30 independent searches
python main.py --mode visualize
python main.py --mode visualize --topology-file results/data/reproduction_seed42_topologies.json
```

The graphical view requires a desktop Matplotlib backend. Initialise/reset, advance one iteration, and choose deterministic or LLM agents and baseline or saved evolved topology. Selecting LLM mode makes real local calls when stepping. If no evolved topology was loaded, the view explains how to provide one. Node accuracy is an evaluator overlay; agents cannot read it. Interactive LLM inference is synchronous and can temporarily occupy the window.

All parameters live in `config.py`. `Config()` contains the supplied initial pilot settings. Profiles and CLI overrides make resource limits explicit:

| Profile | Population | Generations | Search tasks/run | Independent searches | Held-out tasks/run | Planned LLM calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| smoke | 3 | 2 | 1 | 1 | 2 | 108 |
| pilot | 4 | 4 | 2 | 3 | 30 | 3,096 |
| research | 4 | 4 | 2 | 30 | 30 | 30,960 |

Each simulation uses two rounds, 24 directed messages, and 12 inference calls in LLM mode. An elite's measured fitness is inherited without re-evaluation; all offspring are evaluated even if their edge list duplicates an earlier candidate. Counts include search and both held-out conditions.

The implementation pilot uses three independent searches with smaller task banks:

```bash
python main.py --mode experiment --profile smoke --runs 3 --test-scenarios 3 \
  --deterministic-reference
```

That command makes 396 LLM calls: 180 search decisions and 216 held-out decisions. Run the one-simulation LLM mode first to estimate seconds per call on your hardware; multiply by the dry-run count. Loading, model cache, prompt length and thermal effects make this an estimate. The larger profiles are provided for subsequent research, not silently represented as completed experiments.

Other controls include `--seed`, `--rounds`, `--population`, `--generations`, `--runs`, `--fitness-scenarios`, and `--test-scenarios`. Configure context/output limits, message bytes, field lengths, memory, temperature and timeout in `config.py`. Changing these defines a new experiment; never vary them between paired conditions.

## Tests

```bash
python -m unittest discover -s tests -v
OLLAMA_INTEGRATION=1 python -m unittest discover -s tests -p test_agent.py -v
python -m analysis.audit --prefix reproduction_seed42
```

The default suite uses deterministic rules and mocked HTTP responses. The actual local inference test is explicitly skipped unless enabled. It checks the installed model rather than downloading one. Tests cover synchronous graph-distance propagation, private memory, local-only observations, hidden truth separation, graph mutation, parent inheritance, rank probabilities, elitism, budgets, exact fitness, failures, seeded repeatability, paired exports, full-state snapshot isolation and saved-experiment audit failures.

The audit command is a repeatable validation of saved observations. It replays selection with exact integer field counts, verifies the selected graph, checks every trajectory and paired budget, compares the held-out CSV with raw states, verifies archived source hashes, and recomputes accuracy, incorrect rates and missing rates. It makes no model calls. It writes derived `_audit.json` and `_condition_metrics.csv` files while preserving the original data. Changed CSV values, unselected evaluation topologies and modified source archives cause a failed audit.

The six-node deterministic ring is a useful manual check: accuracy is `1/6 → 3/6 → 5/6` over iterations `0 → 1 → 2`. It reaches `1` after three rounds. This is evidence about information propagation under the reference rule, not LLM performance.

## Read and reproduce results

Experiment files have a unique prefix; existing prefixes are protected against overwrite. Single simulations and standalone searches use descriptive filenames and overwrite their previous same-seed output. `--dry-run` writes nothing and does not call Ollama.

| File suffix in `results/data/` | Contents |
| --- | --- |
| `_metadata.json` | Controls, versions, model digest, source hashes, prompt, planned/actual counts, status |
| `_source.json` | Exact launch code, automatically archived for new experiments and verified against source hashes |
| `_validation.json` | Included pilot's original one-off validation record, retained as historical evidence |
| `_audit.json`, `_condition_metrics.csv` | Rerunnable exact-count replay, budget/source checks, fractions, and per-run accuracy/wrong/missing summaries |
| `_network_analysis.csv` | Joined topology/matrix, exact reference fractions, measured accuracy/error rates, reachability gap and observed knowledge-transition counts |
| `_scenarios.json` | Ground truth, field assignments and controlled seeds, separated into search and held-out banks |
| `_simulations.jsonl` | Every measured simulation: full knowledge/memory history, per-agent accuracy, costs, failures, decision seeds and actual local LLM contexts in new runs |
| `_held_out.csv` | One row per independent search × held-out scenario × condition |
| `_trajectories.csv` | One row per recorded iteration; new exports include JSON-encoded `states`, `memories` and `decision_contexts` beside the numerical metrics |
| `_search.csv` | Candidate fitness, `edge_list`, topology measurements (`edges` is the count) and search cost |
| `_evolution.csv` | Best/mean/population fitness, elite references and labelled-topology diversity |
| `_topologies.json` | Ring and each run's search-selected graph, including centralities |
| `_summary.json` | Within-run task variation, between-run variation, paired differences, costs and non-completions; new runs summarise incorrect/missing rates beside accuracy |
| `_deterministic_reference.csv` | Optional explicit-rule evaluations of the same selected topologies |

Seven standard figure types are saved under `results/figures/`: ring, an example selected graph, time trajectory, condition comparison, fitness, diversity and path length versus accuracy. The audit additionally writes `_network_analysis.png`, comparing exact reference scores with measured reconstruction and showing correct/incorrect/missing fractions together. The example graph is the first selected non-ring graph, or the first run if all retain the ring; this display rule does not use held-out accuracy. Filenames and titles distinguish LLM measurements from deterministic references. Error bars show sample SD, not confidence intervals. One independent search has no estimable between-search SD, represented as JSON `null`.

Use the same source, package versions, config, seed and Ollama model digest to reproduce a study. All independent searches use different search/evolution seeds. All conditions and runs use the same held-out task bank; decision seeds match by task, round and agent. Condition order is randomised within pairs. Ollama/GPU results may still vary across versions or hardware despite fixed seeds. Time and token consumption can also vary with caching.

New manifests hash only `main.py`, `config.py`, and direct Python files in the four project packages and `tests/`. Virtual environments, third-party packages, results and unrelated files are excluded. New experiments automatically archive that exact source. Historical manifests and raw logs are retained unchanged, including `my_repeated_pilot`'s overly broad manifest. Historical pilot memory was not directly logged; the new logger does not retroactively invent it.

**Global state is explicitly recorded as S(t)={(K_i(t), M_i(t))}.** `states[i]` contains agent i's knowledge and `memories[i]` contains its private memory at iteration zero and after each update. A context used for decision t+1 is checked against S(t). Single runs save a trajectory CSV beside the JSON result. The included `llm_simulation_seed102` demonstrates three snapshots and twelve actual Ollama contexts. [Time indexing and reconstruction example](docs/theory.md#exported-global-state-st)

Check metadata `status` before interpreting a run. An interrupted/failed run is not a completed study. Inference failures preserve prior states and receive their resulting score; known token totals exclude unreported counts, and `token_unknown_calls` identifies that limitation. No failed call is replaced by a deterministic decision. No significance claim is made by the analysis.

## Original measured pilot and reproduction

The completed `llm_repeated_pilot` uses installed `qwen2.5:1.5b`, three independent searches and three common held-out tasks per search. It made 396 actual decisions with no response failures and took about 6.6 minutes. Mean final held-out accuracy was **50.0% for the ring and 50.9% for search-selected networks**. The mean paired change was **+0.93 percentage points**, with **3.34 percentage points SD across the three run means**. Run-level changes were 0.00, +4.63 and −1.85 percentage points. This mixed, small pilot does not establish an improvement or statistical significance. The larger supplied pilot and research profiles have not been run.

The exact-count replay confirms the same 15 evaluated topologies and three selected graphs. The original launch observations and source snapshot are in Git commit `7f8f63d`. The checked-out `reproduction_seed42` repeats the same seeded experiment and reproduces its paired accuracy changes. [Original results archive](https://github.com/AreArjane/Complex-system/tree/7f8f63d4cee6888736634ff2b99f6a43671b3812/AgenticEvolution/results) · [Reproduction summary](results/data/reproduction_seed42_summary.json) · [Methods and results](docs/methodology.md#completed-pilot-results)

Use **`llm_repeated_pilot` as the citable experimental prefix**. The separate `my_repeated_pilot` is a rerun of the same seeded design, not three additional independent searches. The report and audit use reference fractions **5/6** for the ring and runs one/three and **8/9** for run two, avoiding misleading last-bit differences in old decimal exports.

Across independent run means, ring outcomes are 50.00% correct, 34.26% incorrect and 15.74% missing. Selected-network outcomes are 50.93% correct, 36.42% incorrect and 12.65% missing. Thus fewer missing fields accompany more wrong fields; the small accuracy gain does not imply more reliable information consolidation. These are observations, not evidence of an experimentally isolated misinformation cascade or memory effect.

The joined network analysis quotes deterministic reconstruction as **5/6** for the ring and selected runs one/three and **8/9** for selected run two. It separates structural reachability from wrong and missing reachable values. State-transition counts show no correct-to-wrong or correct-to-missing changes in this pilot; wrong entries first appear when previously null fields are filled. This sharpens the error interpretation without changing the original measurements.

The code stores and exports `AgentNetwork.adjacency_matrix` and uses it for neighbour lookup and reachability. Collective reconstruction is measured on a graph chosen outside the run. The evidence for emergence and self-organisation is discussed in the theory notes. [Theory](docs/theory.md#micro-macro-and-collective-behaviour) · [Network analysis of the seed-42 reproduction](results/data/reproduction_seed42_network_analysis.csv)

## Study the mechanisms

Source comments marked `# Curriculum:` name the relevant lecture or part of the supplied synthesis. `# External:` identifies a method, tool or project-specific implementation detail outside that material. The `# Baseline` and `# Evolved` comments follow the fixed ring and search-selected topology through construction, evaluation and display.

- [Theory](docs/theory.md): equations, curriculum concepts and reference propagation.
- [Architecture](docs/architecture.md): class responsibilities and lifecycle diagrams.
- [Methodology](docs/methodology.md): controlled comparison, actual experiment scope and validity limits.
- [Learning guide](docs/learning_guide.md): manual implementations, worked reasoning, exercises and oral questions.
- [Scientific report](docs/report.md): the measured pilot, course alignment, interpretation and validity limits.

Course alignment now also uses the user-supplied **Developing and Evaluating an LLM-Based Multi-Agent Network: Project-oriented synthesis of ITI41225 — Complex Systems Modelling and Digital Evolution, Lectures 1–9**, supplied on 6 December 2026. It is cited as a supplied synthesis, not as independently inspected original lecture slides. Its broader suggested experiments do not change this study's topology-only design.
