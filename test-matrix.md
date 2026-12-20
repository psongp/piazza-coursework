# Test Matrix

Date: 20 December 2026

## Coursework scenarios

| Cases | What was tested | Test function |
|---|---|---|
| TC01-TC03 | Register four users, log in and reject unauthenticated requests | test_tc01_to_tc07 |
| TC04-TC07 | Create three Tech posts and retrieve them | test_tc01_to_tc07 |
| TC08-TC13 | Like, dislike and comment on posts | test_tc08_to_tc20 |
| TC14-TC19 | Create Health posts and check what happens when a post expires | test_tc08_to_tc20 |
| TC20 | Find the most-active Tech post | test_tc08_to_tc20 |

## Additional checks

| What was tested | Test function |
|---|---|
| Server health | test_health |
| Request without a token | test_missing_token |
| Duplicate email and incorrect login details | test_registration_and_login_errors |
| Invalid and expired tokens | test_invalid_and_expired_tokens |
| Multiple topics and invalid post data | test_post_validation_and_filtering |
| Repeating and changing reactions, invalid comments and expired posts | test_reaction_and_comment_edges |
| Posts with equal activity and topics without live posts | test_ranking_edges |
| Authentication across all protected endpoints | test_all_business_endpoints_are_protected |
| Retrieving stored data after restarting the application | test_database_persistence |

## Unit tests

| Rule | Test function |
|---|---|
| Before, at and after expiry | test_expiry_boundaries |
| Adding, repeating and changing reactions | test_reaction_transitions |
| Ranking posts and resolving ties | test_ranking_tie_breakers |

## Results

| Type | Passed | Failed | Skipped |
|---|---:|---:|---:|
| API tests | 11 | 0 | 0 |
| Unit tests | 3 | 0 | 0 |
| Total | 14 | 0 | 0 |

All tests were run locally using python -m pytest -v.

Temporary SQLite databases were used to avoid affecting
the development database.

There was one warning concerning httpx, but all tests passed.

Full results: evidence/03-testing/pytest-results.txt

Cloud deployment and Kubernetes persistence will be tested separately.