# CI checks

GitHub Actions runs on pushes, pull requests, and manual dispatch. It performs:

- strict YAML linting;
- Ansible linting;
- syntax checks for every playbook;
- task expansion for the management and route-peer orchestrators;
- an offline configuration test for loading files and validating group/key
  references.

CI does not deploy NetBird, contact a management server, or install packages on
a route-peer host.
