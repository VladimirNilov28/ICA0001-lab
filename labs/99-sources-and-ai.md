# Sources and AI use

<!-- working:start -->
> Required transparency (course sample document, section "Allikad ja AI kasutus"). Keep this list current
> through the semester; do not reconstruct it at the end. Never record invented output as a result.
<!-- working:end -->

## Sources

| Source | Used for | Lab |
|---|---|---|
| Course materials (`docs/Lab_ICA0001/`, cited by file name) | Course criteria and procedure references | TP01, TP04 |
| Recovered conversation excerpts supplied by the owner | Reconstructed Proxmox, GRUB, bridge, Tailscale and UFW history; not a substitute for raw output | Infrastructure, TP01, TP04 |
| Proxmox Hardware screenshots supplied by the owner | Current VM IDs, ISO attachments and virtual hardware shown in the UI | TP01 |
| [VyOS User Guide](https://docs.vyos.io/en/rolling/index.html) | Official reference for VyOS installation, CLI, routing, firewall and configuration; use documentation matching the installed release | Infrastructure, TP01 |
| [Tailscale Linux installation guide](https://tailscale.com/docs/install/linux) | Cross-check installation command and daemon setup | Infrastructure, TP01 |
| [Ubuntu Server firewall documentation](https://ubuntu.com/server/docs/security-firewall/) | Cross-check UFW command syntax | TP04 |

## AI assistance

| Used for | Lab | What was verified independently | What was corrected |
|---|---|---|---|
| Organizing and editing recovered infrastructure history; reconciling conversation excerpts with screenshots and repository notes | Infrastructure, TP01, TP04 | Current VM hardware values against the supplied Proxmox screenshots; project check behavior against repository source. No Proxmox or guest command was rerun. | Kept conflicting historical VM numbering separate from the latest screenshots; distinguished MacBook-to-guest subnet-route success from the failed Proxmox-to-guest ping; marked unconfirmed changes as unknown; omitted management and tailnet identifiers. |

AI did not run tests or make live changes to Proxmox, VyOS, Ubuntu, Tailscale or UFW. Historical claims still need current command output before being treated as present-day state.
