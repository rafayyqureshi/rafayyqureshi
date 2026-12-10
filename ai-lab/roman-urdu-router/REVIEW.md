# Roman Urdu Inbox Review — v0.1.0 preview

A dependency-free, offline human-review worklist for the Roman Urdu Ticket Router. Intended for small support teams who want to review uncertain and mixed-intent tickets without uploading customer messages to an AI service.

## Quick start

Python 3.10+; run from this directory:

~~~sh
python triage.py challenge.jsonl decisions.jsonl
python review_inbox.py challenge.jsonl decisions.jsonl review.html
python -m unittest -v test_review_inbox
~~~

Open review.html locally in a browser. Filter model-flagged items, choose final queues, and export resolved.jsonl. Unresolved rows are excluded from export. Changes are held in the current page until exported; reloading resets them. The generated report contains the original ticket text, so protect the file like the source inbox. No external resources, analytics, server or API keys are required by this component.

The two input JSONL files must have matching unique string IDs. Decision records carry action (route or review), queue (one of account, delivery, payment, refund, or null for review), and reasons. The output records have id and queue.

## Why this direction?

Existing projects include [Hinglish Complaint Router](https://github.com/faizdevx/Hinglish-Complaint-Router), a multilingual research prototype, and [Multilingual Support Agent](https://github.com/musadiq7860/multilingual-support-agent), which uses a hosted AI API and backend. [Bilingual Ticket Triage Adapter](https://huggingface.co/abuzarkhan/bilingual-ticket-triage-adapter) provides a model requiring a separate base model. This project targets a narrower workflow: CPU-only, no-dependency routing plus an exportable human-review sheet. It does not claim to be the first offline support triage system.

## Verification and limits

Five focused unit tests cover safe HTML escaping, duplicate IDs, mismatched input IDs, invalid queues, and unresolved tickets. A local CLI smoke test generated an HTML report from two synthetic tickets. JavaScript syntax checked with Node. Full browser interaction testing is pending: the test environment blocks local file navigation. The underlying model was evaluated on small synthetic sets, not independent production inboxes. This preview is not an official GitHub release.

## Release acceptance criteria

- Reproduce unit tests and complete cross-platform browser export tests.
- Include an explicitly scoped open-source license, changelog, documented ZIP and SHA-256 checksum.
- Provide sample inbox, sample decisions and an example report; verify installation and removal.
- Publish a versioned GitHub Release only after the package is verified and the release exists.

No paid services are required. Delete the downloaded files to uninstall the standalone tool.
