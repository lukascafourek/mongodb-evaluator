// Compare the output of the parser and analyzer against a corpus of MongoDB queries.
package main

import (
    "encoding/json"
    "fmt"
    "os"
    "github.com/bytebase/omni/mongo/analysis"
    "github.com/bytebase/omni/mongo/ast"
    "github.com/bytebase/omni/mongo/parser"
)

// main reads a corpus and emits one record per source, retaining parser failures.
func main() {
    var queries map[string]string
    if err := json.NewDecoder(os.Stdin).Decode(&queries); err != nil {
        panic(err)
    }
    results := map[string]any{}
    for id, source := range queries {
        nodes, err := parser.Parse(source)
        result := map[string]any{"statements": len(nodes)}
        if err != nil {
            result["error"] = err.Error()
        } else if len(nodes) == 1 {
            result["kind"] = fmt.Sprintf("%T", nodes[0])
            if c, ok := nodes[0].(*ast.CollectionStatement); ok {
                result["collection"] = c.Collection
                // Keep the chain of methods for analysis, e.g. find().sort().limit().
                chain := []string{c.Method}
                for _, method := range c.CursorMethods {
                    chain = append(chain, method.Method)
                }
                result["chain"] = chain
                result["analysis"] = analysis.Analyze(c)
                // Include the AST in the output for queries that start with '@' to avoid cluttering the output.
                if len(id) > 0 && id[0] == '@' {
                    result["ast"] = c
                }
            }
        }
        results[id] = result
    }
    if err := json.NewEncoder(os.Stdout).Encode(results); err != nil {
        panic(err)
    }
}
