# Public Access and Dissemination Plan

**Coagulopathy endpoint - draft for integration into the Phase 2 submission.**
The National Institutes of Health challenge requires a single final plan. This endpoint
plan remains subject to team review and scientific and rights approval. The five-page
limit applies to the final plan.

## 1. Public solution and analytical coverage

The proposed solution contains curated measurements, compound and position-specific
chemistry tables, provenance, data dictionaries, methods and code. The candidate export
retains every canonical analytical row and the curated recovery records so the broadest
possible evidence remains available for review. It preserves current provisional grades,
uncertainties, missingness and evidence lanes. Inclusion in a candidate is not scientific
admission, model eligibility or permission to release a record publicly.

The source documents used to derive those records are separate from the solution. No
third-party document copies are bundled by default. Source records retain citations,
identifiers, access routes and exact evidence locations. A source-file restriction does not
automatically exclude a numerical measurement from analysis.

## 2. Separate rights decisions

The intended licence for team-owned data compilation and documentation is Creative
Commons Attribution 4.0 International; the intended code licence is the MIT licence.
The final release must carry the approved licence texts. Any grant, including a grant to
the United States Government, covers only rights the team owns or may lawfully license.
Third-party documents, figures, expression and protected database content retain their
own terms. No blanket grant is made over separately owned material.

The source manifest preserves each historical licence class and records three separate
fields: `source_file_redistribution`, `source_file_conditions` and
`public_package_include`. Permissions recorded as `PERMITTED` remain subject to their
conditions and item-specific exceptions. `PERMISSION_REQUIRED` means a general permission
has not been established. `UNRESOLVED` includes conflicting terms and conditions that
have not been established for the proposed distribution. Noncommercial and NoDerivatives
licences may permit sharing under their conditions; they are not categorically prohibited.
All source copies are excluded from the current candidate regardless of category.

Reuse of extracted factual data is reviewed independently. This review considers the
particular content, copied expression, database rights and access conditions; a tag is not
legal clearance. The intended default is to release eligible curated measurements and
provenance and link to original publications. Release restrictions must not silently erase
scientifically useful measurements from the analytical master tables.

## 3. Reproducible candidate and public access

`python3 scripts/build_public_candidate.py --output /absolute/new/directory` builds a
candidate archive using an explicit allowlist. It includes analytical tables, sanitized
curated extraction and recovery views, schema, methods, code and source manifests. It
excludes third-party source copies, cached responses, raw search payloads, search logs,
archives and existing binary workbooks or generated documents. The final package may
add a checked workbook and submission documents produced from the approved export.

Explicit quote-bearing fields longer than 25 whitespace-delimited words are replaced by
traceable hashes in export views only. The manifest counts the transformations and checks
that analytical master inputs remain byte-identical. This threshold is an engineering
minimisation rule, not a legal safe harbour. Other copied expression and short quotes
still require review before release.

Public users can analyse the supplied tables offline. Full re-extraction and verification
against source text require lawful access to originals through the manifest or an
appropriately controlled evidence archive. A source path is an evidence reference, not a
promise that the source is present in the public package. Source-dependent build scripts
are supplied for inspection and are not guaranteed to run on sanitized extraction views.

The planned distribution is a versioned public repository plus an archival deposit with a
persistent Digital Object Identifier. The deposit location, dataset licence and preservation
arrangements must be confirmed before submission. Public access to approved releases
will not require registration or a subscription to the dataset. Access to original publisher
materials may require an independent licence or institutional access.

## 4. Dissemination and continuity

Publish the approved dataset, documentation, access instructions and this plan together.
Announce the release through relevant oligonucleotide research communities and a methods
publication. Provide a worked analysis demonstrating separation of evidence lanes,
provisional grades and admitted modeling inputs. Examples must not imply scientific
approval for records awaiting adjudication.

The archival release and permissive licences over rights the team controls will enable
continued research if the team stops maintaining the project. The intended Government
grant is non-exclusive, irrevocable, royalty-free and worldwide, including authority to
permit others to use, reproduce, distribute and adapt the licensed solution. Final legal
wording and the scope of that grant require review; it cannot extend to third-party rights
the team does not hold. The source-access manifest remains available if source copies
cannot be distributed with the dataset.

## 5. Existing repository exposure and release gates

The repository was already public before this correction. A complete endpoint snapshot
has now been preserved in a durable, hash-verified archive. The forward correction removes
128 source/evidence payloads from this tracked endpoint tree while retaining the original
local copies, ignored by version control, for authorized analysis. The evidence manifest
and access instructions document preservation and restoration. This does not erase prior
commits, other branches, forks or downloads. History remediation requires a coordinated
separate change and cannot recall copies already obtained by others.

Final release requires scientific admission, extracted-data reuse review, fulfilment of
any source-specific conditions, consistency between the actual package and documents,
and approval of hosting and licence arrangements. Passing structural checks or applying
a source-file tag does not satisfy these gates. Open scientific decisions and provisional
grades remain visible to users. Every release will record input hashes, row coverage,
export transformations and the decisions supporting its scope.

## 6. Stewardship

Versioned releases preserve corrections and their evidence. Issue reports should identify
the relevant measurement or source identifier and evidence location. Restricted quotations
are not needed in a public issue: the citation, locus and recorded hash support an audit
using lawfully accessed originals. Custodians will maintain the access manifest and
preservation record so evidence remains discoverable if publisher links change.
