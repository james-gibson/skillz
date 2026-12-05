Feature: inspect a bundle of skills
  A bundle is a set of skills inspected together. The manifest is authored;
  the record is derived and never typed.

  Scenario: a bundle names one requirement per member
    Given a manifest naming its members and its keeper
    When each member declares one requirement with a scope and a verifier
    Then the requirement profile passes

  Scenario: a member with no requirement
    Given a manifest naming three members
    And requirements for two of them
    When the bundle is inspected
    Then the requirement profile fails
    And the member without a requirement is named

  Scenario: two members copy one paragraph
    Given two members of a bundle with the same paragraph
    When the bundle is inspected
    Then the placement profile fails
    And both members are named

  Scenario: a member changed after it was sealed
    Given a member whose tree changed after sealing
    When the bundle is inspected
    Then the placement profile fails
    And the seal command is named

  Scenario: a verdict is edited by hand
    Given a derived inspection record
    When one verdict in the record is changed
    Then the read-only inspection refuses the record
    And the declared verdict is reported against the derived one

  Scenario: the record is written only on pass
    Given a bundle with a failing requirement
    When the record is written
    Then no record is written
