Feature: refuse every mutation of a bundle record
  The deployment ships the checker that satisfies bundle-inspect. It is proved
  the same way the claim is: by mutation.

  Scenario: a correct bundle passes
    Given a bundle whose members are sealed and required
    When the deployment inspects it
    Then every profile passes
    And the record carries the derived position

  Scenario: a member with no requirement
    Given a bundle with a requirement removed
    When the deployment inspects it
    Then the requirement profile fails
    And the missing member is named

  Scenario: a local path in shipped text
    Given a member whose text cites a home directory
    When the deployment inspects it
    Then the placement profile fails
    And the path is named

  Scenario: two members copy one paragraph
    Given two members with the same paragraph
    When the deployment inspects it
    Then the placement profile fails
    And both members are named

  Scenario: a member changed after sealing
    Given a sealed member whose tree changed
    When the deployment inspects it
    Then the placement profile fails
    And the seal command is named

  Scenario: a link that no longer matches the canon
    Given a gate link edited to an unknown token
    When the deployment inspects it
    Then the gate is refused
    And the canonical token is named

  Scenario: a derivation edited by hand
    Given a record whose magnitude was changed
    When the deployment inspects it
    Then the record profile fails
    And the recomputed value is named

  Scenario: a verdict edited by hand
    Given a record whose verdict was flipped
    When the deployment inspects it
    Then the record profile fails
    And the declared verdict is reported against the derived one

  Scenario: a broken bundle is never written
    Given a bundle with a placeholder invariant
    When the record is written
    Then nothing is written

  Scenario: a rotation with no class
    Given a bundle manifest that states no penny class
    When the deployment inspects it
    Then the requirement profile fails
    And the missing class is named

  Scenario: a zero-cost rotation priced at zero
    Given a bundle that prices a rotation at zero
    When the deployment inspects it
    Then the requirement profile fails
    And the witness class is named
