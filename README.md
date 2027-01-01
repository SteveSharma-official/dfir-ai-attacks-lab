# DFIR and AI Attacks: Companion Labs

Hands-on labs for *No Human at the Keyboard. Investigating AI-Driven Breaches: A Digital Forensics and Incident Response Field Guide* by Steve Sharma (in development).

You investigate one fictional breach at Victorian Cross Health Group, from a telephone call to a board briefing. The checkers do not test whether you can run a tool. They test whether your **findings** are supported by the evidence, including the parts you cannot prove.

## Quick start
```
python -m pip install -r requirements.txt
python shared/scripts/check-setup.py
cd chapter-01/lab-01-breach-archetype-classifier
```
Then follow the chapter, or the README in the lab folder. Python 3.11 or later. No administrator rights, cloud account, licence or API key. Windows steps are in [Getting started](docs/getting-started.md).

## The labs
| Lab | Title | What you practise | Main tools | Hours |
|---|---|---|---|---|
| [1.1](chapter-01/lab-01-breach-archetype-classifier) | Classify five breach briefs | Claim or finding? Headers, egress | Python | 2 |
| [2.1](chapter-02/lab-01-agent-or-script) | Agent, script or person? | Reading the shape of a web log | DuckDB SQL, IIS logs | 2.5 |
| [3.1](chapter-03/lab-01-obligation-clock) | Build the obligation clock | Awareness times and sealed records | YAML, hashing | 2 |
| [4.1](chapter-04/lab-01-defensible-collection) | 500 endpoints in 24 hours | Coverage and custody | SHA-256 manifests | 3 |
| [5.1](chapter-05/lab-01-first-hour-decisions) | The containment clock | What each decision destroys | Simulator | 2 |
| [6.1](chapter-06/lab-01-four-hour-triage) | Four-hour triage | Reconciling tool output | Volatility, Hayabusa, Chainsaw, EvtxECmd and Dissect output | 4 |
| [7.1](chapter-07/lab-01-first-access-to-objective) | First access to objective | Clock offsets, joins, gaps | DuckDB, Plaso, Timesketch export | 4 |
| [8.1](chapter-08/lab-01-credential-compromise-map) | Credential-compromise map | Kerberoasting, DCSync, rule tuning | Sigma, pySigma, SQLite | 3.5 |
| [9.1](chapter-09/lab-01-four-hashes-one-behaviour) | Four hashes, one behaviour | Behaviour rules and authorship | YARA-X, Sigma, capa | 3 |
| [10.1](chapter-10/lab-01-shadow-data) | What did they read? | Confirmed, possible and unknown counts | DuckDB, Entra and Azure log formats | 3 |
| [11.1](chapter-11/lab-01-supplier-evidence-kit) | Interrogate the supplier pack | Grading a supplier's statement | DuckDB | 2.5 |
| [12.1](chapter-12/lab-01-voice-and-email-fraud) | The engineer on the plane | Media custody, transcript testing | WAV analysis, email headers | 3 |
| [13.1](chapter-13/lab-01-prove-what-the-agent-did) | Prove what the agent did | Evidence states for agent actions | Trace and gateway logs | 4 |
| [14.1](chapter-14/lab-01-verify-the-ai-analyst) | Verify the AI analyst | Precision, omissions, planted text | Python | 2.5 |
| [15.1](chapter-15/lab-01-report-that-survives) | Write it, then attack it | Findings that survive a withdrawn exhibit | Exhibit linter | 3.5 |
| [16.1](chapter-16/lab-01-prove-they-are-out) | Prove they are out | Exit criteria and watch windows | Python | 3 |
| [17.1](chapter-17/lab-01-finding-to-detection) | Finding to detection | Two-sided rule tests | Sigma, pySigma, SQLite | 3 |
| [18.1](chapter-18/lab-01-capstone) | Capstone | The whole case, 20 exhibits, late evidence | Your choice | 8 |

Hours are estimates. Nobody outside the project has timed them yet.

## How a lab works
1. **Start.** The unfinished work fails, and the checker says why.
2. **Investigate.** Answer from the exhibits and cite them.
3. **Validate.** Run the checker until your findings hold.
4. **Break it safely.** A copy of the evidence, or of the argument, is damaged.
5. **Repair.** Correct the finding, not the checker.
6. **Seal.** Record hashes of what you submitted.

"Unknown, because logging was off" can be the right answer. A confident guess across a gap fails.

## Evidence states
| State | Use it when |
|---|---|
| Claimed | Only a person, a supplier or the agent itself says so |
| Recorded | One system logged it |
| Corroborated | An independent record shows the same thing |
| Contradicted | Independent evidence shows otherwise |
| Unknown | The evidence is missing, so you cannot say |

[AgentDFIR](https://github.com/efij/AgentDFIR) uses a similar scheme and is worth studying.

## Repository map
| Folder | Purpose |
|---|---|
| `chapter-NN/` | One lab per chapter, numbered to match the book |
| `shared/generators/` | Seeded code that rebuilds every exhibit: `python shared/generators/build_all.py` |
| `shared/scripts/` | Setup check and rule conversion |
| `detections/` | The Chapter 8 Sigma rule, its KQL and test events |
| `templates/` | Custody log, exhibit register, finding, AI-use record, provider request |
| `docs/` | Getting started, case facts, validation status |
| `tests/` | The full sequence of all 18 labs, and repository checks |

`tools.lock.yaml` records the version, licence and check status of each tool.

## Spoilers
Worked answers are in each lab's `solution/` folder, and [case facts](docs/case-facts.md) gives away the plot. Try first. Instructor notes are kept elsewhere.

## Safety, licence and law
Synthetic data only. See [SECURITY.md](SECURITY.md). Victorian Cross Health Group and every other organisation in the case are fictional and are not connected with any real organisation of a similar name. Code, data and templates use the [MIT licence](LICENSE). Nothing here is legal advice.
