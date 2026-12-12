#!/usr/bin/env bash
# Proves three guards against hand edits of the real tree (T2 spec, "Done means" step 4), each edit undone at once and checked
# byte for byte. Runs the already-built guard tests (--no-build): the guards read the files, not the binaries.
set -u
R=/f/ZatProj/ClaudeCode/AgenticTeam/pilot/pcs/lead/orders
cd "$R" || exit 2

prove() {
  local name="$1" file="$2" filter="$3" edit="$4"
  local before after
  if [ -n "${ONLY:-}" ] && [ "$ONLY" != "$name" ]; then return; fi
  before=$(sha256sum "$file" | cut -d' ' -f1)
  cp "$file" "$file.bak"
  sed -i "$edit" "$file"
  if cmp -s "$file" "$file.bak"; then echo "[$name] the edit changed nothing: NOT PROVEN"; mv "$file.bak" "$file"; return; fi
  echo "[$name] edited $file; running $filter"
  dotnet test tests/Orders.Guards -c Release --no-build --filter "FullyQualifiedName~$filter" 2>&1 \
    | grep -E "^\s+Failed |Assert\.|Passed!|Failed!|Collection:" | head -n 8
  echo "[$name] test exit=${PIPESTATUS[0]}"
  mv "$file.bak" "$file"
  after=$(sha256sum "$file" | cut -d' ' -f1)
  [ "$before" = "$after" ] && echo "[$name] restored byte for byte" || echo "[$name] RESTORE MISMATCH"
}

prove clock src/Orders.Api/Services/OrderMapping.cs ForbiddenCallsTests.TheServerReadsNoClockAndHoldsNoAddress \
  '/^public static class OrderMapping/,/^{/ s/^{/{\n    private static readonly DateTime LoadedAt = DateTime.UtcNow;/'
prove reverse-reference src/Orders.Domain/Orders.Domain.csproj DependencyGraphTests.TheProjectsPointOneWay \
  's#<Project Sdk="Microsoft.NET.Sdk" />#<Project Sdk="Microsoft.NET.Sdk">\n  <ItemGroup>\n    <ProjectReference Include="..\\Orders.Api\\Orders.Api.csproj" />\n  </ItemGroup>\n</Project>#'
prove migration-edit src/Orders.Data/Migrations/20261209202937_Initial.Designer.cs MigrationGeneratorCheck.TheCommittedMigrationsAreTheGeneratedOnes \
  '0,/Surrogate key\./s//Surrogate key, edited by hand./'
prove migration-edit-main src/Orders.Data/Migrations/20261209202937_Initial.cs MigrationGeneratorCheck.TheCommittedMigrationsAreTheGeneratedOnes \
  '0,/Surrogate key\./s//Surrogate key, edited by hand./'
ls src/Orders.Api/Services/*.bak src/Orders.Domain/*.bak src/Orders.Data/Migrations/*.bak 2>/dev/null && echo "LEFTOVER BACKUPS" || echo "no backups left"
