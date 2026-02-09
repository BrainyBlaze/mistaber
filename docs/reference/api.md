# Python API Reference

This reference is auto-generated from source code docstrings.

## Core Engine

### MistaberEngine

::: mistaber.engine.engine.MistaberEngine
    options:
      members:
        - __init__
        - configure
        - is_loaded
        - ask
        - query
        - compare
        - analyze
        - explain
        - query_preferred
        - check_completeness
        - query_with_completeness

## Machloket Detection

### MachloketDetector

::: mistaber.engine.machloket.detection.MachloketDetector
    options:
      members:
        - __init__
        - find_machloket
        - find_machloket_between

### Machloket

::: mistaber.engine.machloket.detection.Machloket

## DSL Compiler

### compile_hll

::: mistaber.dsl.compiler.compile_hll

### compile_hll_file

::: mistaber.dsl.compiler.compile_hll_file

### CompileError

::: mistaber.dsl.compiler.CompileError

## Completeness Checking

### CompletenessChecker

::: mistaber.engine.completeness.CompletenessChecker

### MissingFact

::: mistaber.engine.completeness.MissingFact

## Explanation

### Derivation

::: mistaber.engine.explain.derivation.Derivation
