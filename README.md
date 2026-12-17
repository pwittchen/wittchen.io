wittchen.io
===========

[![Publish Website](https://github.com/pwittchen/wittchen.io/actions/workflows/deploy.yml/badge.svg)](https://github.com/pwittchen/wittchen.io/actions/workflows/deploy.yml)

Source of [wittchen.io](https://wittchen.io), my personal website and blog, built with [Hugo](https://gohugo.io/) and a modified [PaperMod](https://github.com/adityatelange/hugo-PaperMod/) theme.

```
hugo new content/notes/my-new-note.md   # new note
hugo server                             # preview
hugo server -D                          # preview with drafts
```

Pushing to `master` builds and deploys the site with GitHub Actions.
