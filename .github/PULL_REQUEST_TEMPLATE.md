## Summary

<!-- Briefly describe what this PR changes and why. -->

## Type of Change

- [ ] Bug fix (offline scripts, validators, rough-cut / NLE export, or plugins)
- [ ] Skill / prompt / director workflow improvement
- [ ] Model card / capability routing update (dated & verified on live surface)
- [ ] Documentation / bilingual parity / GitHub Pages website
- [ ] Test coverage / CI improvement

## Verification Checklist

- [ ] `python3 -m unittest discover -s tests -v` passes locally
- [ ] `python3 scripts/check_bilingual.py` passes (H2 heading parity + version parity)
- [ ] `python3 scripts/package_skill.py --verify` passes (`dist/dramake.skill` rebuilt if `skills/dramake/` changed, `< 300 KB`)
- [ ] If touching `skills/dramake-*/SKILL.md`, `tests/test_subskills_standalone.py` passes (zero `../` broken links)
- [ ] If touching plugin manifests, `tests/test_plugins.py` passes
- [ ] No API keys, private home paths, signed URLs, or unconsented third-party likenesses included

## Related Issues

<!-- Closes #... -->
