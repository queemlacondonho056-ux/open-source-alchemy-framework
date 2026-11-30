# Original Project Integrity Report

## 1. Scope

This report covers the isolation of the private reference project during the creation of this public framework candidate.

The private project path and private character name are intentionally not reproduced in this repository.

## 2. Pre-creation path checks

Checks performed before creating files:

| Check | Result |
|---|---|
| Authorized original path exists | yes |
| Authorized new path existed before creation | no |
| New path is outside the original path | yes |
| Original path is not inside the new path | yes |
| Parent of new path exists | yes |
| Symlink/junction risk at target | no target existed; no link used |
| Target created inside the authorized location | yes |

The new project was created at the owner-authorized location:

```text
D:\DSH\open-source-alchemy-framework
```

The original project is a sibling directory. No symbolic link, junction or directory mount was used to bridge them.

## 3. Direct write audit

All files authored by this task are inside:

```text
D:\DSH\open-source-alchemy-framework
```

Direct operations used in this task targeted only that directory.

No original-project source file, configuration, database, cache, log or asset was intentionally written by this task.

## 4. Important limitation: ambient runtime services

During this task, the private project's normal background services may update its own runtime files. This is outside the public project's write path.

At the time of the snapshot, the following original runtime files had recent modification times:

```text
MEMORY.md          modified after the snapshot began
SHARED-STATE.md    modified after the snapshot began
```

These are runtime-generated shared files, not files authored by this public project. They indicate that the original project has active services that write its own state independently of this task.

Because no pre-task cryptographic baseline was captured, this report **cannot prove** that the original project's runtime-generated files are byte-identical to their state before the task. It can only state that this task did not intentionally write them.

If strict byte-for-byte proof is required, the owner must:

1. stop or pause original runtime writers;
2. capture a pre-task hash manifest;
3. repeat the check after the task;
4. compare the manifests.

This report does not recommend stopping those services without owner approval.

## 5. Selected read-only hash snapshot

The following SHA-256 values were captured read-only for future comparison. They are a snapshot, not a baseline.

```text
AGENTS.md              eb380a54e31d155fa0a81cdcee46ac6f290e2d7df986703d17c94199a87e6f48
SOUL.md                e3099f81a9365e07f7990e61e3db6e93f3e2941c1952787c66493eea69821f90
agent/soul.py          c3cd73c4b8d78012780529f3527cfefa6413d45e7804b02729f2fb42b08641c4
agent/selfcore.py      d6d63e32255ca140985bdd8113974fe05324cfdeeaed68c5d0d8609a495f9ecc
agent/runtime.py       84e7f1f37f27526694b88a84597aa2947a5d2ca7424c096f17dd0ebc101e4c43
agent/memory.py        145a9aaa42aa5bfe370bf795cbeabe0e9f124523bf1a7b6c812f35ddd2e2f258
agent/context.py       aae950cad883c4e90e6788529f6ffbe0dbfc0cf8989f5915099de79b24ffd368
agent/shared.py        463062dc3e65dc2f18d03210d25651b193bb7ec569d67405bb5b9f3a63f52708
agent/wishgen.py       74e89028d40ceb7c96476bd740fc70e34296e8e148eb506b004fd0a0f1128255
agent/deliberation.py  04b683cabf69e83242dd832f7a8734e75b09eb14d56fc5119b39c08dc5ab193d
```

The snapshot covers selected architecture files only; it is not a hash of the entire original tree.

## 6. Data boundary verification

The public project contains no:

- private character profile;
- real memory or conversation data;
- account UID, cookie, token or API key;
- platform execution history;
- Live2D/3D/voice assets;
- private logs or databases.

The independent test suite includes a coarse check that public source and documentation do not contain the private project path or private character name.

## 7. Conclusion

- The public project is physically separate.
- No direct write to the private project was performed by this task.
- The private project has active runtime writers, so byte-level immutability cannot be guaranteed without a baseline.
- The private project's source was treated as read-only for architecture analysis.
- Publication must wait for owner review and a final secret/privacy scan.
