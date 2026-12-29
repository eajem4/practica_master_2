---
name: git-sprints
description: Use of git in this project's sprints - branches, commits, merging into main and closing tags. Use it when the human asks how to start, save or close a sprint in git.
---

# Git in the sprints

These rules are part of `AGENTS.md` and carry the same weight. The commands that change git are run by
the human: explain them, in Spanish, and do not run them yourself.

- `main` contains only finished sprints and changes reviewed by the human. Nobody works directly on it,
  except to save the sprint 0 skeleton.
- Each sprint has its own branch, `sprint-NN`, created from an up-to-date `main`.
- After reviewing the output of each agent that writes files, the human makes a commit:
  `Sprint 1: tests en rojo`.
- When step 9 is finished, in this order:
  1. make the last commit on the branch;
  2. merge the branch into `main` with a merge commit, no *squash*, through a *pull request* or with
     `git merge --no-ff sprint-NN`;
  3. tag `main` as `cierre-NN`;
  4. create the next sprint's branch from `main`.
- The sprint 0 tag is `cierre-00`. Agents compare against the previous sprint's tag to know what has
  changed, so it is never moved or deleted.
