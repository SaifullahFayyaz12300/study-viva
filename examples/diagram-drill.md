# Diagram drill: draw it from memory

Examiners love a diagram question because it cannot be faked by
rereading. The drill finds the parts of your notes that are
diagrams in words and makes you draw them with the notes shut.
Labels in the check lines come only from your notes.

Notes (`notes.md`):

```markdown
# Network design

The network architecture has three layers. First the core, then
distribution, finally access.

## Packet flow

The process is: **sender** -> **router** -> **receiver**.
First the sender builds the packet, then the router forwards it.

## Definitions

A subnet is a smaller part of a network. It has its own range.
```

```bash
python3 study_viva.py diagram notes.md --weak "Packet flow"
```

```text
# Diagram drill - draw it from memory

Paper out, notes shut. Draw first, check after.
Weak diagram parts first.

## 1. Packet flow (weak)
Diagram signal in your notes: flow, process.
- Draw the boxes from memory, in order, before looking at the check lines.
- Label every box and every arrow; an unlabelled arrow is where viva marks go.
- Say the flow in one breath, start to finish, pointing at each box as you name it.
- Say what breaks if one box is removed. That is the examiner's follow-up.

## Check lines - look only after drawing

- Packet flow
  Labels your notes give: sender, router, receiver
```

"Definitions" is not drilled: a definition that merely mentions a
network is not a diagram. If a box or an arrow will not come from
memory, that part goes back to weak.
