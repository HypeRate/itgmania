# Contributing

Bug reports and focused pull requests are welcome.

Before reporting a problem, include your ITGmania version, Simply Love version, operating system, installation method, and the displayed connection state. Describe how to reproduce the issue and the expected result. Remove personal HypeRate IDs, private credentials, health data, and unrelated content from screenshots or logs.

Run the checks in [README.md](README.md#development) before opening a pull request. Keep Lua compatible with 5.1 and preserve the module-only installation: do not patch the game bundle or existing theme scripts. Tests should use synthetic readings and temporary folders, without a live device or private credentials.

The bundled HypeRate application key is intentionally distributed for ID-only setup. Do not add any other credentials. Report a suspected security issue through [GitHub's private security reporting](https://github.com/HypeRate/itgmania/security/advisories/new), rather than posting sensitive details in a public issue.
