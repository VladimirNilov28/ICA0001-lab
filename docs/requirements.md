# Requirements traceability matrix

Maps course criteria and engineering prerequisites to GitHub Issues, implementation and evidence.

**Status of this document: all TP01-TP06 rows are `Not Started`.** Nothing has been implemented or
verified for the laboratories.

## How to read this

Sources and confidence:

| Label | Meaning |
|---|---|
| Course (verified) | ID and meaning taken from the original course materials (`kontrollkriteeriumid.pdf` of each work package, extracted from the local `Lab_ICA0001.rar`). Descriptions are short English paraphrases; the originals are Estonian and are not committed. |
| Issue mapping | Which issue covers which ID comes from the "Course traceability" field of the GitHub Issues. It is derived from the issues, not from the course materials. Issues #8-#12 additionally cite the exercise IDs CH01-CH20. |
| Inferred | Engineering prerequisites (TP00) and course-level documentation rules; IDs `ENG-nn` and `DOC-nn` are assigned locally, not by the course. |

Check type in brackets after each description is the course's own classification: `script` (self-check
script can verify), `manual` (instructor observation, evidence or explanation), `both`.
The course's self-check scripts verify one machine's current state only; they are not committed here.

Status values: `Not Started`, `In Progress`, `Implemented`, `Verified` (implemented and evidenced).
Implementation and Evidence columns hold a link once something exists, otherwise `-`.

Coverage check: all 155 course IDs below appear in at least one issue's traceability field (no
unmapped ID was found).

## Assessment context (course lecture slides)

Documentation 20 points (threshold 11), combined mid-term defence 40 (threshold 20), final defence 40
(threshold 20); total at least 51 and every sub-threshold. A work package counts as done only if the result
survives a full shutdown and restart. Defences are oral and are not represented in this repository.

## Course-level documentation rules (inferred from "Juhised dokumentatsiooni koostamiseks")

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| DOC-01 | One individual consolidated document for the whole course, extended during the labs | [#34](https://github.com/VladimirNilov28/ICA0001-lab/issues/34) | [report.md](report.md) skeleton | - | In Progress |
| DOC-02 | Each work package has its own section: goal, configuration/changes, verification, result, conclusion | [#34](https://github.com/VladimirNilov28/ICA0001-lab/issues/34) | [report.md](report.md) skeleton (TP01-TP06) | - | In Progress |
| DOC-03 | Needed evidence sits with its section, with an explanation of what it proves; no full terminal history | [#34](https://github.com/VladimirNilov28/ICA0001-lab/issues/34) | [evidence/README.md](evidence/README.md), [templates](templates/) | - | In Progress |
| DOC-04 | Long logs and scripts may be separate appendices with a clear reference to work package and check | [#34](https://github.com/VladimirNilov28/ICA0001-lab/issues/34) | Appendix B in [report.md](report.md) | - | In Progress |
| DOC-05 | Final submission: one searchable-text PDF plus appendices if needed | [#2](https://github.com/VladimirNilov28/ICA0001-lab/issues/2), [#34](https://github.com/VladimirNilov28/ICA0001-lab/issues/34) | Rendering path checked in [tp00-bootstrap-validation.txt](evidence/tp00/tp00-bootstrap-validation.txt) | [tp00-bootstrap-validation.txt](evidence/tp00/tp00-bootstrap-validation.txt) | Verified (skeleton only) |
| DOC-06 | No six separate reports and no additional summary report | [#34](https://github.com/VladimirNilov28/ICA0001-lab/issues/34) | Single [report.md](report.md) | - | Verified |
| DOC-07 | Sources and AI use described transparently (course sample document and lecture slides) | [#34](https://github.com/VladimirNilov28/ICA0001-lab/issues/34) | Section in [report.md](report.md) | - | In Progress |
| DOC-08 | Peer check done; at least one correction made after feedback documented | [#33](https://github.com/VladimirNilov28/ICA0001-lab/issues/33) | Section in [report.md](report.md) | - | Not Started |

## Engineering prerequisites (TP00, inferred from issue acceptance criteria)

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| ENG-01 | Proxmox host inventory and resource budget | [#1](https://github.com/VladimirNilov28/ICA0001-lab/issues/1) | - | - | Not Started |
| ENG-02 | Accessible console for recovery | [#1](https://github.com/VladimirNilov28/ICA0001-lab/issues/1) | - | - | Not Started |
| ENG-03 | Safe network and storage plan | [#1](https://github.com/VladimirNilov28/ICA0001-lab/issues/1) | [architecture.md](architecture.md) (design only, TBD items) | - | In Progress |
| ENG-04 | Instructor approval for hypervisor deviation recorded if needed (course examples use VirtualBox) | [#1](https://github.com/VladimirNilov28/ICA0001-lab/issues/1) | [ADR-0001](decisions/0001-proxmox-kvm-virtualization.md) (Proposed) | - | Not Started |
| ENG-05 | Repository structure exists | [#2](https://github.com/VladimirNilov28/ICA0001-lab/issues/2) | Repository tree | [tp00-bootstrap-validation.txt](evidence/tp00/tp00-bootstrap-validation.txt) | Verified |
| ENG-06 | Evidence is linked to criteria | [#2](https://github.com/VladimirNilov28/ICA0001-lab/issues/2) | This matrix, [evidence/README.md](evidence/README.md) | [tp00-bootstrap-validation.txt](evidence/tp00/tp00-bootstrap-validation.txt) | Verified |
| ENG-07 | Report renders as searchable PDF | [#2](https://github.com/VladimirNilov28/ICA0001-lab/issues/2) | [report.md](report.md) | [tp00-bootstrap-validation.txt](evidence/tp00/tp00-bootstrap-validation.txt) | Verified (skeleton only) |
| ENG-08 | Public visibility reviewed | [#2](https://github.com/VladimirNilov28/ICA0001-lab/issues/2) | README Security section | [tp00-bootstrap-validation.txt](evidence/tp00/tp00-bootstrap-validation.txt) | Verified (reported, not changed) |
| ENG-09 | Evidence and actual results recorded; no credentials or private keys committed | [#2](https://github.com/VladimirNilov28/ICA0001-lab/issues/2) | `.gitignore`, `make docs` | [tp00-bootstrap-validation.txt](evidence/tp00/tp00-bootstrap-validation.txt) | Verified |
| ENG-10 | CI runs unprivileged checks | [#3](https://github.com/VladimirNilov28/ICA0001-lab/issues/3) | [ci.yml](../.github/workflows/ci.yml) | [tp00-ci-run.txt](evidence/tp00/tp00-ci-run.txt) | Verified |
| ENG-11 | Local commands documented | [#3](https://github.com/VladimirNilov28/ICA0001-lab/issues/3) | [CONTRIBUTING.md](../CONTRIBUTING.md), Makefile | [tp00-bootstrap-validation.txt](evidence/tp00/tp00-bootstrap-validation.txt) | Verified |
| ENG-12 | Optional work does not delay course submission | [#3](https://github.com/VladimirNilov28/ICA0001-lab/issues/3) | Done in the bootstrap session (about the 0.75 h estimate); #35 stays deferred, see [roadmap.md](roadmap.md) | - | Verified (#3 only) |

## Course criteria (TP01-TP06)

### TP01

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| TP01-K01 | ISO originates from an official Ubuntu source (URL and exact filename) (manual) | [#4](https://github.com/VladimirNilov28/ICA0001-lab/issues/4) | - | - | Not Started |
| TP01-K02 | ISO SHA-256 matches the published hash (manual) | [#4](https://github.com/VladimirNilov28/ICA0001-lab/issues/4) | - | - | Not Started |
| TP01-K03 | Lab contains a workstation and a server with different names and roles (manual) | [#4](https://github.com/VladimirNilov28/ICA0001-lab/issues/4) | - | - | Not Started |
| TP01-K04 | Network plan includes an outbound network and an isolated lab network (manual) | [#4](https://github.com/VladimirNilov28/ICA0001-lab/issues/4) | - | - | Not Started |
| TP01-K05 | VMs use the planned firmware (UEFI), confirmed in VM config and guest (both) | [#4](https://github.com/VladimirNilov28/ICA0001-lab/issues/4), [#5](https://github.com/VladimirNilov28/ICA0001-lab/issues/5) | - | - | Not Started |
| TP01-K06 | Ubuntu and a non-empty, distinct hostname are identifiable (script) | [#5](https://github.com/VladimirNilov28/ICA0001-lab/issues/5) | - | - | Not Started |
| TP01-K07 | Root filesystem and disks identified (disk, partition, filesystem, mount point) (manual) | [#5](https://github.com/VladimirNilov28/ICA0001-lab/issues/5) | - | - | Not Started |
| TP01-K08 | At least one non-loopback interface is up with an address (or reason explained) (script) | [#5](https://github.com/VladimirNilov28/ICA0001-lab/issues/5) | - | - | Not Started |
| TP01-K09 | NAT and lab interfaces are associated with roles by address and route (manual) | [#5](https://github.com/VladimirNilov28/ICA0001-lab/issues/5) | - | - | Not Started |
| TP01-K10 | Both systems fully updated (update, full-upgrade, autoremove; dpkg audit) (both) | [#5](https://github.com/VladimirNilov28/ICA0001-lab/issues/5) | - | - | Not Started |
| TP01-K11 | Failed systemd units checked (script) | [#5](https://github.com/VladimirNilov28/ICA0001-lab/issues/5) | - | - | Not Started |
| TP01-K12 | Server has the OpenSSH package and a running service (manual) | [#6](https://github.com/VladimirNilov28/ICA0001-lab/issues/6) | - | - | Not Started |
| TP01-K13 | Ed25519 lab key created for an ordinary user (permissions 700/600, no private key in evidence) (both) | [#6](https://github.com/VladimirNilov28/ICA0001-lab/issues/6) | - | - | Not Started |
| TP01-K14 | Baseline of both VMs saved and interpreted (text output, at least five conclusions) (manual) | [#5](https://github.com/VladimirNilov28/ICA0001-lab/issues/5) | - | - | Not Started |
| TP01-K15 | VMs boot after a full shutdown and required state persists (both) | [#7](https://github.com/VladimirNilov28/ICA0001-lab/issues/7) | - | - | Not Started |
| TP01-K16 | Independent backup exists (not only in the VM's own storage; hash matches) (manual) | [#7](https://github.com/VladimirNilov28/ICA0001-lab/issues/7) | - | - | Not Started |
| TP01-K17 | Recovery path documented in 8-12 steps (import, UEFI, disk, networks, identity) (manual) | [#7](https://github.com/VladimirNilov28/ICA0001-lab/issues/7) | - | - | Not Started |
| TP01-K18 | Recoverability verified (import/copy boot or guided walkthrough) (manual) | [#7](https://github.com/VladimirNilov28/ICA0001-lab/issues/7) | - | - | Not Started |
| TP01-K19 | At least one fault diagnosed (symptom, check, cause, fix, recheck) (manual) | [#7](https://github.com/VladimirNilov28/ICA0001-lab/issues/7) | - | - | Not Started |
| TP01-K20 | Evidence set contains no secrets or unnecessary personal data (manual) | [#7](https://github.com/VladimirNilov28/ICA0001-lab/issues/7) | - | - | Not Started |

### TP02

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| TP02-K01 | Work is done on an Ubuntu system (script) | [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) | - | - | Not Started |
| TP02-K02 | Required commands present (find, grep, lsblk, findmnt, df, du, stat) (script) | [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) | - | - | Not Started |
| TP02-K03 | Workspace is under the learner's home directory (manual) | [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) | - | - | Not Started |
| TP02-K04 | Mutating commands are confined to the workspace (manual) | [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) | - | - | Not Started |
| TP02-K05 | Root filesystem has free space (script) | [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) | - | - | Not Started |
| TP02-K06 | Inode usage checked (script) | [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) | - | - | Not Started |
| TP02-K07 | Practice dataset is complete (config, list, log, large file, link objects) (manual) | [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) | - | - | Not Started |
| TP02-K08 | find skips cache and archive trees (-prune) (manual) | [#9](https://github.com/VladimirNilov28/ICA0001-lab/issues/9) | - | - | Not Started |
| TP02-K09 | Multi-extension find is correctly grouped (manual) | [#9](https://github.com/VladimirNilov28/ICA0001-lab/issues/9) | - | - | Not Started |
| TP02-K10 | grep excludes the cache directory (manual) | [#9](https://github.com/VladimirNilov28/ICA0001-lab/issues/9) | - | - | Not Started |
| TP02-K11 | Extended regex matches two terms (manual) | [#9](https://github.com/VladimirNilov28/ICA0001-lab/issues/9) | - | - | Not Started |
| TP02-K12 | Size search finds files over 2 MiB (manual) | [#9](https://github.com/VladimirNilov28/ICA0001-lab/issues/9) | - | - | Not Started |
| TP02-K13 | Time search separates recent from old files (manual) | [#9](https://github.com/VladimirNilov28/ICA0001-lab/issues/9) | - | - | Not Started |
| TP02-K14 | Broken symbolic link found (manual) | [#9](https://github.com/VladimirNilov28/ICA0001-lab/issues/9) | - | - | Not Started |
| TP02-K15 | stdout and stderr redirected separately (manual) | [#10](https://github.com/VladimirNilov28/ICA0001-lab/issues/10) | - | - | Not Started |
| TP02-K16 | tee creates a visible audit trail (manual) | [#10](https://github.com/VladimirNilov28/ICA0001-lab/issues/10) | - | - | Not Started |
| TP02-K17 | Complex filenames handled safely (manual) | [#10](https://github.com/VladimirNilov28/ICA0001-lab/issues/10) | - | - | Not Started |
| TP02-K18 | Key found via local help (manual) | [#10](https://github.com/VladimirNilov28/ICA0001-lab/issues/10) | - | - | Not Started |
| TP02-K19 | File types distinguished (manual) | [#10](https://github.com/VladimirNilov28/ICA0001-lab/issues/10) | - | - | Not Started |
| TP02-K20 | Block device, filesystem and mount point related (both) | [#11](https://github.com/VladimirNilov28/ICA0001-lab/issues/11) | - | - | Not Started |
| TP02-K21 | Safe removal of storage media (manual) | [#11](https://github.com/VladimirNilov28/ICA0001-lab/issues/11) | - | - | Not Started |
| TP02-K22 | df vs du difference understood (manual) | [#11](https://github.com/VladimirNilov28/ICA0001-lab/issues/11) | - | - | Not Started |
| TP02-K23 | Inode experiment is bounded and verified (both) | [#11](https://github.com/VladimirNilov28/ICA0001-lab/issues/11) | - | - | Not Started |
| TP02-K24 | locate vs find difference clear (manual) | [#11](https://github.com/VladimirNilov28/ICA0001-lab/issues/11) | - | - | Not Started |
| TP02-K25 | Exit codes interpreted correctly (manual) | [#12](https://github.com/VladimirNilov28/ICA0001-lab/issues/12) | - | - | Not Started |
| TP02-K26 | pipefail effect demonstrated (manual) | [#12](https://github.com/VladimirNilov28/ICA0001-lab/issues/12) | - | - | Not Started |
| TP02-K27 | Integrated data flow answers a question (manual) | [#12](https://github.com/VladimirNilov28/ICA0001-lab/issues/12) | - | - | Not Started |
| TP02-K28 | Results persist in a new terminal (manual) | [#12](https://github.com/VladimirNilov28/ICA0001-lab/issues/12) | - | - | Not Started |

### TP03

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| TP03-K01 | Ubuntu with APT tooling present (script) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | - | - | Not Started |
| TP03-K02 | Package state is not half-configured (script) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | - | - | Not Started |
| TP03-K03 | Package sources reviewed (manual) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | - | - | Not Started |
| TP03-K04 | Full-upgrade changes reviewed beforehand (manual) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | - | - | Not Started |
| TP03-K05 | Correct upgrade sequence used (both) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | - | - | Not Started |
| TP03-K06 | Pending upgrades checked (script) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | - | - | Not Started |
| TP03-K07 | Package origin and actual version evidenced (manual) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | - | - | Not Started |
| TP03-K08 | Package and file association shown (manual) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | - | - | Not Started |
| TP03-K09 | Other package formats distinguished (supporting knowledge) (manual) | [#13](https://github.com/VladimirNilov28/ICA0001-lab/issues/13) | - | - | Not Started |
| TP03-K10 | Access matrix exists (manual) | [#14](https://github.com/VladimirNilov28/ICA0001-lab/issues/14) | - | - | Not Started |
| TP03-K11 | Work done as ordinary user with a working admin path (script) | [#14](https://github.com/VladimirNilov28/ICA0001-lab/issues/14) | - | - | Not Started |
| TP03-K12 | Groups created with correct roles (manual) | [#14](https://github.com/VladimirNilov28/ICA0001-lab/issues/14) | - | - | Not Started |
| TP03-K13 | Lab users have correct UID, home and groups (manual) | [#14](https://github.com/VladimirNilov28/ICA0001-lab/issues/14) | - | - | Not Started |
| TP03-K14 | Password and aging state checked without exposing secrets (manual) | [#14](https://github.com/VladimirNilov28/ICA0001-lab/issues/14) | - | - | Not Started |
| TP03-K15 | User account rename (manual) | [#14](https://github.com/VladimirNilov28/ICA0001-lab/issues/14) | - | - | Not Started |
| TP03-K16 | Shared directories have correct owner, group and mode (manual) | [#15](https://github.com/VladimirNilov28/ICA0001-lab/issues/15) | - | - | Not Started |
| TP03-K17 | SGID group inheritance demonstrated (manual) | [#15](https://github.com/VladimirNilov28/ICA0001-lab/issues/15) | - | - | Not Started |
| TP03-K18 | umask leaves required group permission (manual) | [#15](https://github.com/VladimirNilov28/ICA0001-lab/issues/15) | - | - | Not Started |
| TP03-K19 | Two group members can collaborate (manual) | [#15](https://github.com/VladimirNilov28/ICA0001-lab/issues/15) | - | - | Not Started |
| TP03-K20 | Excess cross-group access denied (manual) | [#15](https://github.com/VladimirNilov28/ICA0001-lab/issues/15) | - | - | Not Started |
| TP03-K21 | ACLs used only as a justified exception (manual) | [#15](https://github.com/VladimirNilov28/ICA0001-lab/issues/15) | - | - | Not Started |
| TP03-K22 | Special permissions audited safely (manual) | [#15](https://github.com/VladimirNilov28/ICA0001-lab/issues/15) | - | - | Not Started |
| TP03-K23 | Main sudoers syntax valid (script) | [#16](https://github.com/VladimirNilov28/ICA0001-lab/issues/16) | - | - | Not Started |
| TP03-K24 | Separate sudoers drop-in file (manual) | [#16](https://github.com/VladimirNilov28/ICA0001-lab/issues/16) | - | - | Not Started |
| TP03-K25 | Rule allows only the exact command (manual) | [#16](https://github.com/VladimirNilov28/ICA0001-lab/issues/16) | - | - | Not Started |
| TP03-K26 | Allowed sudo action succeeds (manual) | [#16](https://github.com/VladimirNilov28/ICA0001-lab/issues/16) | - | - | Not Started |
| TP03-K27 | Changed argument or another file denied (manual) | [#16](https://github.com/VladimirNilov28/ICA0001-lab/issues/16) | - | - | Not Started |
| TP03-K28 | Permission fault diagnosed layer by layer (manual) | [#16](https://github.com/VladimirNilov28/ICA0001-lab/issues/16) | - | - | Not Started |
| TP03-K29 | Pre-removal checks for account done (manual) | [#16](https://github.com/VladimirNilov28/ICA0001-lab/issues/16) | - | - | Not Started |
| TP03-K30 | Recovery plan usable (manual) | [#16](https://github.com/VladimirNilov28/ICA0001-lab/issues/16) | - | - | Not Started |
| TP03-K31 | Result persists in a new session (manual) | [#17](https://github.com/VladimirNilov28/ICA0001-lab/issues/17) | - | - | Not Started |
| TP03-K32 | No secrets or unjustified personal data in evidence (manual) | [#17](https://github.com/VladimirNilov28/ICA0001-lab/issues/17) | - | - | Not Started |

### TP04 (script-checked, N04)

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| N04-01 | Lab interface exists (script) | [#18](https://github.com/VladimirNilov28/ICA0001-lab/issues/18), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-02 | Server lab address and prefix configured (script) | [#18](https://github.com/VladimirNilov28/ICA0001-lab/issues/18), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-03 | Route uses the expected interface and source address (script) | [#18](https://github.com/VladimirNilov28/ICA0001-lab/issues/18), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-04 | Name resolves to the documented address (or IP-only use is deliberate) (script) | [#18](https://github.com/VladimirNilov28/ICA0001-lab/issues/18), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-05 | OpenSSH server installed and service active (script) | [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-06 | sshd -t exits 0 (script) | [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19), [#20](https://github.com/VladimirNilov28/ICA0001-lab/issues/20), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-07 | SSH listens on the configured port (script) | [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-08 | Effective PermitRootLogin forbids ordinary root login (script) | [#20](https://github.com/VladimirNilov28/ICA0001-lab/issues/20), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-09 | authorized_keys contains the TP01 key fingerprint (or justified substitute) (script) | [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-10 | Home, .ssh and authorized_keys have safe ownership and permissions (script) | [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-11 | UFW active with default incoming deny (script) | [#21](https://github.com/VladimirNilov28/ICA0001-lab/issues/21), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-12 | SSH rule has the expected source network, protocol and port (script) | [#21](https://github.com/VladimirNilov28/ICA0001-lab/issues/21), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-13 | Local TCP port answers (script) | [#21](https://github.com/VladimirNilov28/ICA0001-lab/issues/21), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-14 | No unexpected failed network/SSH units (script) | [#21](https://github.com/VladimirNilov28/ICA0001-lab/issues/21), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-15 | OpenSSH package state visible (installed and candidate full versions) (script) | [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| N04-16 | Effective AllowAgentForwarding documented (script) | [#20](https://github.com/VladimirNilov28/ICA0001-lab/issues/20), [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |

### TP04 (manual/instructor, M04)

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| M04-01 | Network diagram matches the current state of both VMs (manual) | [#18](https://github.com/VladimirNilov28/ICA0001-lab/issues/18) | - | - | Not Started |
| M04-02 | Host key trust: fingerprint compared out of band (console) (manual) | [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19) | - | - | Not Started |
| M04-03 | New key-based session from the workstation (manual) | [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19) | - | - | Not Started |
| M04-04 | Permitted path: TCP and SSH succeed from the workstation (manual) | [#19](https://github.com/VladimirNilov28/ICA0001-lab/issues/19), [#21](https://github.com/VladimirNilov28/ICA0001-lab/issues/21) | - | - | Not Started |
| M04-05 | Denied path: connection fails from a separate source network (or missing test option honestly described) (manual) | [#21](https://github.com/VladimirNilov28/ICA0001-lab/issues/21) | - | - | Not Started |
| M04-06 | Rollback path: backup and restore step demonstrated (manual) | [#18](https://github.com/VladimirNilov28/ICA0001-lab/issues/18), [#20](https://github.com/VladimirNilov28/ICA0001-lab/issues/20), [#21](https://github.com/VladimirNilov28/ICA0001-lab/issues/21) | - | - | Not Started |
| M04-07 | Diagnostics: symptom, hypothesis, check, one change, recheck (manual) | [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| M04-08 | Evidence safety: no keys, passwords or identifiers (manual) | [#22](https://github.com/VladimirNilov28/ICA0001-lab/issues/22) | - | - | Not Started |
| M04-09 | Agent forwarding decision: explain ssh -A risk, prefer ssh -J where suitable (manual) | [#20](https://github.com/VladimirNilov28/ICA0001-lab/issues/20) | - | - | Not Started |
| M04-10 | Restricted key entry: explain scope of restrict or prove in a safe test (manual) | [#20](https://github.com/VladimirNilov28/ICA0001-lab/issues/20) | - | - | Not Started |
| M04-11 | Package version interpretation (ssh -V, full version, source, security info) (manual) | [#20](https://github.com/VladimirNilov28/ICA0001-lab/issues/20) | - | - | Not Started |

### TP05 (script-checked, P05)

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| P05-01 | Tools present (ps, pgrep, systemctl, journalctl, systemd-analyze, logger) (script) | [#23](https://github.com/VladimirNilov28/ICA0001-lab/issues/23), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-02 | Short-lived process: PID, PPID and NI found; cleaned up with trap (script) | [#23](https://github.com/VladimirNilov28/ICA0001-lab/issues/23), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-03 | TERM ends the test process within a bounded time (script) | [#23](https://github.com/VladimirNilov28/ICA0001-lab/issues/23), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-04 | Health script file exists, root-owned, not world-writable, executable (script) | [#24](https://github.com/VladimirNilov28/ICA0001-lab/issues/24), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-05 | Service unit exists and passes systemd-analyze verify (script) | [#24](https://github.com/VladimirNilov28/ICA0001-lab/issues/24), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-06 | ExecStart uses an absolute path to an existing file (script) | [#24](https://github.com/VladimirNilov28/ICA0001-lab/issues/24), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-07 | Hardening: at least NoNewPrivileges=yes, no unjustified broad access (script) | [#24](https://github.com/VladimirNilov28/ICA0001-lab/issues/24), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-08 | Manual start gives Result=success and exit code 0 (script) | [#24](https://github.com/VladimirNilov28/ICA0001-lab/issues/24), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-09 | Fresh journal contains the health-OK marker (script) | [#24](https://github.com/VladimirNilov28/ICA0001-lab/issues/24), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-10 | Timer unit exists and passes verification (script) | [#25](https://github.com/VladimirNilov28/ICA0001-lab/issues/25), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-11 | Timer uses a valid OnCalendar expression (script) | [#25](https://github.com/VladimirNilov28/ICA0001-lab/issues/25), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-12 | Persistent=true; timer enabled and active (script) | [#25](https://github.com/VladimirNilov28/ICA0001-lab/issues/25), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-13 | list-timers shows the next run (script) | [#25](https://github.com/VladimirNilov28/ICA0001-lab/issues/25), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| P05-14 | Learner's unit is not failed; other system failures reported separately (script) | [#26](https://github.com/VladimirNilov28/ICA0001-lab/issues/26), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |

### TP05 (manual/instructor, M05)

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| M05-01 | Explain program, process, service and unit (manual) | [#23](https://github.com/VladimirNilov28/ICA0001-lab/issues/23), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| M05-02 | Interpret PID, PPID, STAT, NI, CPU and memory output (manual) | [#23](https://github.com/VladimirNilov28/ICA0001-lab/issues/23), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| M05-03 | Justify TERM and KILL as a last resort (manual) | [#23](https://github.com/VladimirNilov28/ICA0001-lab/issues/23), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| M05-04 | Distinguish active, enabled, failed, static and masked (manual) | [#24](https://github.com/VladimirNilov28/ICA0001-lab/issues/24), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| M05-05 | Journal query scoped by boot, unit, time and priority (manual) | [#26](https://github.com/VladimirNilov28/ICA0001-lab/issues/26), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| M05-06 | Failure analysis: hypothesis, one change, rerun of original test (manual) | [#26](https://github.com/VladimirNilov28/ICA0001-lab/issues/26), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| M05-07 | Evidence contains no full authentication log or restricted data (manual) | [#26](https://github.com/VladimirNilov28/ICA0001-lab/issues/26), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |
| M05-08 | Explain timer Persistent=true in relation to calendar scheduling (manual) | [#25](https://github.com/VladimirNilov28/ICA0001-lab/issues/25), [#27](https://github.com/VladimirNilov28/ICA0001-lab/issues/27) | - | - | Not Started |

### TP06 (script-checked, S06)

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| S06-01 | Script exists, is executable, has a Bash header (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-02 | bash -n passes (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-03 | shellcheck passes (justified WARN if the tool is absent) (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-04 | Input validation: invalid user/group name and forbidden path stop before any change (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-04A | TP03 account parameter MANAGED_USER (default insener2) verified with getent; old name not hard-coded (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28) | - | - | Not Started |
| S06-05 | Dry run is the default: no system change, plan visible (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-06 | First run creates the required target state (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-07 | Second run leaves the same state: no duplicates or drift (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-08 | Partial state: only the missing or wrong part is repaired (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-09 | Postcondition: exit 0 only after getent/stat verification (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-10 | Package-management guidance contains update, full-upgrade, autoremove; does not present upgrade as full upgrade (script) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-11 | Backup target exists, is mounted and (where possible) is a different block device from root (script) | [#29](https://github.com/VladimirNilov28/ICA0001-lab/issues/29), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-12 | Backup dry run with the validated target (rsync --dry-run --itemize-changes) (script) | [#29](https://github.com/VladimirNilov28/ICA0001-lab/issues/29), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-13 | Checksum manifest: relative paths, excludes itself, sha256sum -c passes (script) | [#29](https://github.com/VladimirNilov28/ICA0001-lab/issues/29), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-14 | Restore directory exactly validated and empty before restore (script) | [#30](https://github.com/VladimirNilov28/ICA0001-lab/issues/30), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-15 | Restored content verified (diff -qr or equivalent) (script) | [#30](https://github.com/VladimirNilov28/ICA0001-lab/issues/30), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-16 | Metadata check: rsync -aHAX --dry-run shows no difference or differences justified (script) | [#30](https://github.com/VladimirNilov28/ICA0001-lab/issues/30), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |
| S06-17 | Corrupted copy: checksum verification returns non-zero after a test modification (script) | [#29](https://github.com/VladimirNilov28/ICA0001-lab/issues/29), [#31](https://github.com/VladimirNilov28/ICA0001-lab/issues/31) | - | - | Not Started |

### TP06 (manual/instructor, M06)

| Requirement ID | Description | GitHub Issue | Implementation | Evidence | Status |
|---|---|---|---|---|---|
| M06-01 | Explain script contract, danger boundary and rollback (manual) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28) | - | - | Not Started |
| M06-02 | Understand limits of set -Eeuo pipefail (manual) | [#28](https://github.com/VladimirNilov28/ICA0001-lab/issues/28) | - | - | Not Started |
| M06-03 | Justify backup risk, failure domain, retention and recovery objective (manual) | [#29](https://github.com/VladimirNilov28/ICA0001-lab/issues/29) | - | - | Not Started |
| M06-04 | VM snapshot is not named the only independent backup (manual) | [#29](https://github.com/VladimirNilov28/ICA0001-lab/issues/29) | - | - | Not Started |
| M06-05 | Restored file opened or configuration passes its syntax check (manual) | [#30](https://github.com/VladimirNilov28/ICA0001-lab/issues/30) | - | - | Not Started |
| M06-06 | Four diagnostic scenarios resolved causally (manual) | [#32](https://github.com/VladimirNilov28/ICA0001-lab/issues/32) | - | - | Not Started |
| M06-07 | Peer feedback led to one substantive fix and a retest (manual) | [#33](https://github.com/VladimirNilov28/ICA0001-lab/issues/33) | - | - | Not Started |
| M06-08 | Secrets, private keys and access tokens removed from documentation (manual) | [#34](https://github.com/VladimirNilov28/ICA0001-lab/issues/34) | - | - | Not Started |

## TP02 exercise IDs (CH) to issues

The TP02 issues also cite the exercise identifiers from `02/harjutusulesanded.pdf`
(CH01-CH20 exist there). The course criteria TP02-K01..K28 above remain the pass conditions.

| Exercise IDs | GitHub Issue |
|---|---|
| CH01 | [#8](https://github.com/VladimirNilov28/ICA0001-lab/issues/8) |
| CH02-CH08 | [#9](https://github.com/VladimirNilov28/ICA0001-lab/issues/9) |
| CH09-CH13 | [#10](https://github.com/VladimirNilov28/ICA0001-lab/issues/10) |
| CH14-CH18 | [#11](https://github.com/VladimirNilov28/ICA0001-lab/issues/11) |
| CH19-CH20 | [#12](https://github.com/VladimirNilov28/ICA0001-lab/issues/12) |

## Known limitations

- Descriptions are paraphrased by hand; if wording matters for a defence, read the original criterion.
- Issue #31 cites "reboot and VM-copy criteria" without IDs; they are not mapped separately.
- Issue #34 cites the course documentation instructions; they appear as DOC-01..DOC-08.
- Issue #31 maps all S06-01..S06-17 (S06-04A is mapped to #28 only).
- TP04 numbering: `N04-nn` = script-checked, `M04-nn` = manual; likewise `P05`/`M05` and `S06`/`M06`.
  TP01-TP03 use `TPnn-Knn` with a per-row check type.
