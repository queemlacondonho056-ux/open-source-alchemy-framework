# Test Report

## 1. Environment

```text
Python: 3.14.7
OS: Windows
Dependencies: standard library only
Network: none
Real accounts: none
Real LLM: none
Live2D/Music assets: none
```

Tests run inside this project with:

```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
python -B -m unittest discover -s tests -v
```

## 2. Result

```text
Ran 45 tests in 0.211s

OK
```

Exit code: `0`.

Original 24 tests remain in the suite. The 21 added hardening tests cover protocol validation, playback transitions, viseme sequencing, capability enforcement, EventResult and AdapterStatus.

Raw run log: `tests/last-run.txt` (ignored as a generated artifact).

## 3. Coverage map

| Requirement | Test |
|---|---|
| Mock core initializes | `test_init_start_stop` |
| Start/stop | `test_init_start_stop` |
| Multiple modules | `test_personality_and_modules_in_context` |
| Internal/external events | `test_external_event_and_duplicate` |
| Module communication | `test_module_exception_isolated` |
| Blank personality loads | `test_template_is_valid_json` |
| Personality validation | `test_blank_personality_validation` |
| Local/mock environment adapter | `test_local_chat`, `test_mock_environment` |
| Expression/action intent | `test_action_requires_policy` |
| Module failure feedback | `test_module_exception_isolated` |
| Replace memory module | `test_replace_memory_module` |
| No original path dependency | `test_no_original_project_path` |
| Independent run | `test_minimal_example_runs` |
| Desktop capability discovery | `test_capability_discovery` |
| Desktop text event | `test_text_event_and_status` |
| Desktop expression | `test_expression_delivery` |
| Desktop action allowed/denied | `test_action_allowed_and_denied` |
| Desktop speech/playback/viseme | `test_speech_playback_and_viseme` |
| Viseme time contract | `test_viseme_time_contract` |
| Reconnect state | `test_reconnect_states` |
| Initialize alias | `test_initialize_alias` |
| Speech empty-text rejection | `test_speech_rejects_empty_text` |
| Viseme bounds and sequence rejection | `test_viseme_rejects_invalid_time_and_sequence` |
| ActionFeedback enum rejection | `test_feedback_rejects_invalid_status` |
| Audio state/time rejection | `test_audio_rejects_invalid_state_and_negative_time` |
| EventResult schema/top-level export | `test_event_result_top_level_and_schema` |
| Event status validation | `test_event_status_validation` |
| Playback happy path | `test_happy_path` |
| Playback terminal states | `test_terminal_states_do_not_reopen` |
| Playback initial state | `test_illegal_initial_state` |
| Playback duplicate state | `test_duplicate_state_is_idempotent` |
| Playback old timestamp | `test_old_timestamp_rejected` |
| Playback session mismatch | `test_session_mismatch_rejected` |
| Viseme gaps/backwards | `test_gaps_allowed_and_backwards_rejected` |
| Viseme duplicate/conflict | `test_duplicate_and_conflicting_sequence` |
| Viseme independent speech | `test_different_speech_sequences_are_independent` |
| Text-only speech/action rejection | `test_text_only_rejects_speech_and_action` |
| Expression capability enforcement | `test_expression_requires_expression_capability` |
| Audio/viseme capability enforcement | `test_audio_and_viseme_require_capabilities` |
| supported=false and missing capability | `test_supported_false_and_missing` |
| Text input capability | `test_text_receive_requires_text` |
| AdapterStatus typing | `test_adapter_status_is_typed_and_mapping_compatible` |

## 4. Schema validation

Using the already-installed `jsonschema` package (not added as a project dependency):

```text
event.schema.json                 VALID
event-result.schema.json          VALID
state.schema.json                 VALID
adapter-status.schema.json        VALID
memory.schema.json                VALID
wish.schema.json                  VALID
expression.schema.json            VALID
action.schema.json                VALID
safety.schema.json                VALID
speech.schema.json                VALID
playback.schema.json              VALID
viseme.schema.json                VALID
action-feedback.schema.json       VALID
capability.schema.json            VALID
```

Invalid samples rejected by Python:

```text
SpeechIntent(text="")
VisemeEvent(start_ms=-1, duration_ms=1)
ActionFeedback(status="bogus")
```

## 5. What is not tested

- a real LLM provider;
- a real network transport;
- real QQ/WeChat/Bilibili/OpenClaw connectors;
- production memory persistence;
- real TTS/audio playback;
- a real Live2D or Godot renderer;
- concurrency and distributed ordering;
- physical-world safety;
- authentication/authorization;
- clean clone from a Git remote;
- Git history secret scanning;
- full byte-level date-time validation for all string timestamps.

## 6. Interpretation

The tests demonstrate that the public mock contract, desktop-pet protocol mock, runtime validation and state guards run independently of any private project or character asset.

They do not prove production readiness, security, subjective experience, or a working Live2D desktop pet.
