Feature: Sentiment analysis dashboard API
  As a user analyzing customer comments
  I want sentiment, scores and trends computed from ingested comments
  So that I can see how people feel about a topic

  Scenario: Positive comment is analysed and stored
    Given an authenticated client
    When I analyze "I love this wonderful excellent product"
    Then the sentiment is positive
    And the overview counts 1 comment

  Scenario: Negated praise reads as negative
    Given an authenticated client
    When I analyze "this is not good at all"
    Then the sentiment is negative

  Scenario: Anonymous access is rejected
    Given an anonymous client
    When I analyze "I love this wonderful excellent product"
    Then the response is 401
