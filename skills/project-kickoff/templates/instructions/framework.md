# Dependencies and upstream changes

<Identify the upstream projects, supported versions and where to verify their contracts.>

- Check the installed version and existing upstream functionality before adding a dependency.
  Use the project's dependency manager and update the required manifests and lockfiles together.
- Fix defects in shared code at the source. When the upstream is outside our control, document
  the limitation and the evidence for any local adaptation. Keep project-specific policy here.
- Keep local overrides out of commits. Verify the project with the dependencies CI will use.
- <Name the dependency, license and advisory checks and where exceptions are justified.>
