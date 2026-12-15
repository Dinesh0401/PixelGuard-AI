# Local research prototype release checklist

The local prototype is not a production or scientific-validation release. Do not publish experimental learned weights as approved classifiers.

## Reproducible packaging
The Release candidate packaging workflow builds a wheel and source distribution, checks metadata, installs the wheel in an isolated virtual environment outside the checkout and runs the CLI and a controlled benchmark. It uploads packages, the resolved runtime dependency list, source commit, and SHA-256 checksums. The recorded dependency list is for that run, not a fully locked cross-platform environment. No PyPI publication or GitHub release is performed.

## Evidence collection
Use trusted local self-contained HTML and a fresh output directory for each pair. The local comparator exports before.png and after.png; when geometry is complete and no resource requests were blocked, it also exports before-snapshot.json and after-snapshot.json. report.json includes viewport, browser version, normalized source/config hashes and file hashes. The metadata is not a signature or proof of independent authorship. Do not include sensitive screenshots or source. Copy only the screenshots and valid snapshot sidecars to the private study dataset; do not show predictions or report.json to blinded reviewers. Assign source, license, app group and immutable source revision independently. Two reviewers must label each pair independently, with adjudication for disagreement; use the existing annotation audit and study evaluator. Do not derive human labels from automatic results.

## Release gates
- Core and browser integration CI: pass at the chosen source revision.
- Static demo tests and Python/JavaScript parity: pass before publication.
- Docker and Streamlit workflows: pass before advertising local container support.
- Packaging workflow: pass before sharing release-candidate archives.
- Public Pages: configure the repository and dispatch the explicit publication workflow.
- Independent model validation: fresh app groups and real independent labels, frozen decision rules, review workload and missed defects measured jointly.
- Manuscript: confirm authorship and citations, label exploratory findings and report limitations.

The last two scientific steps cannot be replaced by synthetic labels, extra commits or a successful build.
