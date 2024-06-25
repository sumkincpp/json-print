# JSON Print (jp)

This is actually a test project/package with a goal to pretty-print json files in a more readable way.

We could have created something like `jsonfmt`, that would format json files in a more readable way.

`jsonfmt` prettyprints specifix json paths in a file

## JSON Path Syntax

The syntax is similar to the one used in `jq` and `jsonpath`:

- `.` - root
- `.key` - key in object
- `.[index]` - index in array
- `.*` - all keys in object
- `.[*]` - all elements in array
- `.[*].key` - all keys in all elements in array


## Development

### Regenerating fixtures (TEST_GENERATE_FIXTURES=1)

It's possible to regenerate fixtures by setting the `TEST_GENERATE_FIXTURES` environment variable to `1`.

This call will generate source fixtures (output files) that wil have expected output. Please check thoroughly before committing.

```bash
$ TEST_GENERATE_FIXTURES=1 pytest
```