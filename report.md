# Test data report
Generated: 2026-12-23 11:38

## Positive data (customers.csv)
- Records: 10
- Passed validation: 10

## Negative data (negative_cases.csv)
- Records: 8
- Correctly rejected by validator: 8

### Rules broken
- Age outside 18-90: 2
- Phone not starting with 6-9: 1
- Phone not 10 digits: 1
- Email missing @: 1
- Email missing domain: 1
- Empty name: 1
- Status not one of Pending, In Progress, Ready: 1
