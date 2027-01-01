#!/usr/bin/env bash
# Inventory upstream vendor data without running package scripts or installing packages.
set -Eeuo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
out=$(realpath -m "${1:?new output directory}")
[[ ! -e "$out" ]] || { echo 'Output already exists' >&2; exit 1; }
mkdir -p "$out/debs" "$out/extracted" "$out/report"
base=https://raw.githubusercontent.com/theofficialgman/l4t-debs/fa7c837fb89a05c7f0cff82a5095b272e1d39997
while IFS=$'\t' read -r name version arch sha path; do
    [[ -z "$name" || "$name" == \#* ]] && continue
    [[ "$name" =~ ^[a-z0-9-]+$ && "$sha" =~ ^[0-9a-f]{64}$ && "$path" == pool/* && "$path" != *..* && ( "$arch" == arm64 || "$arch" == all ) ]]
    file="$out/debs/$name.deb"
    curl --fail --location --retry 3 --proto '=https' --proto-redir '=https' --tlsv1.2 -o "$file" "$base/$path"
    printf '%s  %s\n' "$sha" "$file" | sha256sum --strict -c -
    [[ $(dpkg-deb -f "$file" Package) == "$name" && $(dpkg-deb -f "$file" Version) == "$version" && $(dpkg-deb -f "$file" Architecture) == "$arch" ]]
    dpkg-deb -I "$file" > "$out/report/$name-control.txt"
    dpkg-deb -c "$file" > "$out/report/$name-files.txt"
    mkdir "$out/extracted/$name"
    dpkg-deb -x "$file" "$out/extracted/$name"
    printf '\n=== %s ===\n' "$name"
    find "$out/extracted/$name" -type f -o -type l | sed "s@^$out/extracted/$name@@" | sort | tee "$out/report/$name-paths.txt"
    while IFS= read -r -d '' f; do
        if head -c 4 "$f" | cmp -s - <(printf '\177ELF'); then
            printf '\n%s\n' "${f#"$out/extracted/$name"}"
            readelf -h "$f" | grep -E 'Class:|Machine:'
            readelf -d "$f" 2>/dev/null | grep -E 'NEEDED|SONAME|RPATH|RUNPATH' || :
        fi
    done < <(find "$out/extracted/$name" -type f -print0) > "$out/report/$name-elf.txt"
done < "$repo/config/parity-lock.tsv"
printf 'Package data only; no maintainer scripts executed. Text reports in %s/report\n' "$out"
