# Safe use

Keep operational data outside the repository, including raw manifests, reports, run identifiers, credentials, policy mappings, receipt exports and dashboard exports. Run the examples in a private temporary directory. Restrict access to generated files. Do not pass secret values on command lines.

Use the scripts with trusted inputs on a dedicated workstation. The reader expects stable files and enough memory to load reports. It is not a service for processing arbitrary uploads. Obtain reference receipts independently through an authenticated connection. Verify database freshness before relying on offline results.

Do not publish incident details, credentials or private environments in issues. Report security problems privately to the maintainer using the smallest synthetic reproduction possible. Scan the exact staged files and reachable Git history before publishing changes.
