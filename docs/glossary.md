# Glossary

This glossary explains terms used when bringing existing AWS infrastructure under Terraform management with adoptable. It is a quick reference for readers who are new to infrastructure as code.

## Terms

**Adoption**
Bringing an existing cloud resource under Terraform management without recreating it. Adoption should preserve the live resource while adding configuration and state records for it.

**Apply**
The Terraform step that makes planned changes. Review a plan carefully before applying, especially when resources already serve production traffic.

**Backend**
The place where Terraform state is stored, such as a remote object store. A shared backend helps a team coordinate changes and locking.

**Discovery**
Finding existing resources in an AWS account or region so they can be reviewed for adoption.

**Drift**
A difference between the real infrastructure and the configuration or state. Drift can happen when resources are changed outside Terraform.

**HCL**
HashiCorp Configuration Language, the language used in Terraform configuration files.

**Import**
Recording an existing resource in Terraform state and linking it to a resource block. Import alone does not write all of the configuration for you.

**Module**
A reusable group of Terraform resources. Modules can standardise patterns, but adopted resources may need review before they fit a module cleanly.

**Plan**
A preview of the changes Terraform intends to make. A clean plan after adoption is a useful sign that configuration matches the live resource.

**Provider**
The plugin that lets Terraform talk to a platform API, such as the AWS provider.

**Resource**
A managed infrastructure object, such as a bucket, queue, table or function.

**State**
Terraform records of managed resources and their attributes. Treat state as sensitive operational data and protect access to it.

## Safety notes

Start with read only discovery where possible, review generated configuration, and check the plan before any apply. Keep a rollback path for production resources.
