# Agent Task Contract

Pakem template. One contract per large agent task, filled in before the agent
starts. The contract is the definition of done. The agent does not edit
`ensures` after starting without the owner's approval.

The shape is borrowed from function contracts: `requires` is what must hold
before the work starts, `ensures` is what the work promises when it ends.
The checker below verifies the shape only. It does not verify that the
promises are true. Truth still comes from tests, live verification, and the
owner's eyes.

## Rules

1. `requires` is checked first. If one requirement is false, the agent stops
   and reports. It does not continue on a guess.
2. `ensures` is the definition of done. Green tests alone are not enough
   when a promised screen or behavior is not proven.
3. `never` names what must not be touched: client data, other repos,
   deploys without approval, secrets.
4. Every `ensures` line needs at least one `proof` line. A proof is a
   command that must pass, a live URL and status, or a visual artifact.
5. `unproven` is written plainly. It lists what only the owner or a real
   device can prove. There is no done claim for that part. When nothing is
   unproven, write one line saying so and why. An empty section is a shape
   error, not a claim.

## Template

Copy the block into one YAML file per task, for example
`contracts/<task-name>.yaml` in the project repo, and fill every line.
Delete the placeholder text. A leftover `<placeholder>` fails the checker.

```yaml
task: <task name>
repo: <repo and branch>
requires:
  - <condition that must hold before starting, checkable>
  - <file, version, or live status the work builds on>
ensures:
  - <promised result, one line per promise>
  - <behavior that changes, named by screen or surface>
never:
  - <what must not be touched, for example client data or a deploy>
proof:
  - command: <test command that must pass>
  - live: <URL and status that must hold after deploy>
  - visual: <screenshot or other visual proof that must exist>
unproven:
  - <what only the owner or a real device can prove>
```

## Example, filled

A generic point-of-sale task. This is a pattern, not a status report.

```yaml
task: new store template in the universal cashier
repo: example/meow-pos, feature branch
requires:
  - APP-MAP.md read, the screen that owns templates is identified
  - the universal cashier URL answers 200 before starting
ensures:
  - the template appears in the universal store template choices
  - the dedicated client variant keeps its current behavior
never:
  - client data and client profiles
  - deploy without the owner's approval
proof:
  - command: the repo test suite passes
  - live: the universal cashier URL answers 200 and the public bundle contains the new template
  - visual: screenshot of the template choices at a phone viewport
unproven:
  - how it feels on the owner's phone
  - receipt printing on the real shop printer
```

## Shape check

```bash
python3 scripts/check-task-contract.py contracts/<task-name>.yaml
```

Exit 0 means the shape holds: `task` and `repo` are filled, the five
sections exist and are not empty, no placeholder text remains, every proof
line names a command, a live check, or a visual artifact, and there is at
least one proof line per `ensures` line. Exit 1 lists every shape error.
Exit 2 means the file is missing or is not valid YAML.

A passing shape check proves nothing about the work itself. It only proves
the contract was filled in. That limit is deliberate and stays written here.
