# MongoDB Comparator

This directory contains the comparator specification, configuration schemas, test cases, and initial Python parser components.

## Structure

| Directory | Contents |
| --- | --- |
| [common/](common/README.md) | Configuration schemas, presets, rules, and scoring policies |
| [BasicTests/](BasicTests/README.md) | Comparison test cases and shared dataset |
| [TaskTests/](TaskTests/README.md) | Assignment-based test cases |
| [HiddenTests/](HiddenTests/README.md) | Prepared datasets and hidden test cases |
| [parsing/](parsing/README.md) | JSON/EJSON result and MongoDB query parsers |
| [tests/](tests/) | Python component tests |

## Current state

The Python parsers are implemented and tested. The resolver, adapters, runtime, comparison logic, and scoring integration are still under development.

The first prototype has 196 required BasicTests acceptance cases, with additional component and protocol tests planned. See [BasicTests](BasicTests/README.md) for the selection and [parsing](parsing/README.md) for the implemented parsers and their tests.
