---
name: tbox-java
description: "Covers Java Swing and AWT authoring with tx: starting the program, finding its window and controls, and scan limits. Use when a tx scan names this skill, when testing a Java desktop program, or when `tx scan` fails on a Swing window with a JTree."
metadata:
  version: "16"
---

# Java desktop authoring with tx

Java programs run on Windows. Syntax: `tx help java`.
Scan a Java window with `tx scan --engine Java`, or name it: `tx desktop window "<title>" --engine java scan`.
Read [references/troubleshooting.md](references/troubleshooting.md) for the ok-but-nothing-happened checklist.

## Start and find
- Start the program with `tb.tasks.call("StartProgram", {...})`. Do not pass `engine=`.
- Find the window with `business_params={"Caption": "<title>"}`.
- Find controls with `name=` or `params={"Text": ...}`.
- Several windows match: the scan lists root refs. Scan one with `tx scan w2`.

## Traps
- `tx scan` fails on a Swing window that contains a `JTree`. Read the control names from the program.
- A scan of a very large screen can take over a minute. Narrow the scan with a filter, `--business-type` or `--root`.
- `ok` only means the action was sent. Verify the result.
