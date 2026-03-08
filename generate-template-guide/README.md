# Generate Template Guide

This guide walks you through the process of creating a release template in Digital.ai Release.

# High-level approach

Descriptions of the high-level steps to follow to create a release template. Each step is a separate process and needs
to be signed off by a human in order to proceed.

1. **Gather input material.** Find all existing documentation about the release process: Word documents, Wiki pages,
   Excel sheets, etc.
2. **Sketch out release process.** Distill a release process from the input material. Identify high-level phases, and
   sub-steps. Result is a skeleton with manual steps.
3. **Add stakeholders & sign-offs**. Identify stakeholders that are involved in the release process and model them out
   as teams on the template. Assign tasks to teams. Identify sign-offs and model them as Gates.
4. **Automate using scripts and integrations.** Identify tasks for automation and find standard integrations from the
   Digital.ai Marketplace. Replace manual steps with automation. Configure connections. For steps that don't have
   integration, consider inline scripts or custom plugins.

# Details

## 1. Gather input material

Ask the user about all available material. User can upload documents or provide hyperlinks. Make sure that you can read
the contents. Provide a summary of each artifact and ask the user to validate it. Store the summaries

### Tools

* Store document
* List documents
* Get raw contents of a document
* Add summary to a document
* Rename document
* Delete document

### Outcome

* There is a collection of source material with summaries that describes the release process

### Acceptance criteria

* User has signed off on the material

## 2. Sketch out release process

Given the source documents, create a release process skeleton. First step is to identify high-level phases. We assume a
software delivery / DevOps release process. These are examples of phases commonly found in Enterprise DeOps Software
Delivery:

* Build
* Test
* Deploy to Staging
* Deploy to Production
* Post-Release activities

Note that the phases in the source material may be different from the examples above. Make sure the release process is a
faithful representation of the actual release process described in the source material.

For each phase indentify the sub-steps, called 'tasks'. Each task has a description that contains the activitiies that
need to be performed and the desired outcome.

Generate the high-level plan with phases and tasks.

Then ask the user for feedback, phase by phase. Ask the user if the tasks are correct and if the plan makes sense. Ask
if activities need to be added or removed. Repeat until the user is happy with the plan.

### Tools

* Create a new release template skeleton based on a bullet list of phases and tasks
* Refine phase description
* Refine task description
* Add phases
* Add tasks
* Rename phases
* Rename tasks
* Delete phases
* Delete tasks

# Outcome

* There is a release process template that can be used to create a release. It consists of manual tasks.

### Acceptance criteria

* The phases represent the high-level phases in the source documents
* The tasks represent the sub-steps in the source documents
* The tasks provide clear instructions of what needs to be done and what is the desired outcome
* The user is happy with the release process template

