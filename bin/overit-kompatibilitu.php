<?php

declare(strict_types=1);

function isArticleId(mixed $value): bool
{
    return is_string($value) && preg_match('/\A[0-9]+\z/', $value) === 1;
}

function isVersion(mixed $value): bool
{
    return is_string($value)
        && preg_match('/\A(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\z/', $value) === 1;
}

function checkEntry(mixed $entry, bool $dependency, ?string $source, ?array $catalog): array
{
    if (!$entry instanceof stdClass) {
        return ['záznam musí být objekt'];
    }

    $errors = [];
    $target = null;
    $articleId = $entry->article_id ?? null;
    if (!isArticleId($articleId)) {
        $errors[] = 'article_id musí být řetězec s číselným ID artiklu';
    } elseif ($catalog !== null) {
        $target = $catalog[$articleId] ?? null;
        if ($target === null) {
            $errors[] = "protilehlý artikl $articleId v katalogu chybí";
        }
    }

    foreach (['variant' => $source, 'target_variant' => $target] as $field => $directory) {
        $variant = $entry->$field ?? null;
        if (!property_exists($entry, $field) || ($variant !== null && (!is_string($variant) || trim($variant) === ''))) {
            $errors[] = "$field musí být název varianty nebo null";
        } elseif ($variant !== null && $directory !== null) {
            $invalidName = strpbrk($variant, "/\\\0") !== false || in_array($variant, ['.', '..'], true);
            if ($invalidName || !is_dir("$directory/varianty/$variant")) {
                $errors[] = "$field odkazuje na neexistující variantu $variant";
            }
        }
    }

    foreach (['version', 'min_version', 'before_version'] as $field) {
        if ($field === 'before_version' && !property_exists($entry, $field)) {
            continue;
        }
        if (!isVersion($entry->$field ?? null)) {
            $errors[] = "$field musí mít formát major.minor.fix";
        }
    }
    $minimum = $entry->min_version ?? null;
    $upper = $entry->before_version ?? null;
    if (isVersion($minimum) && isVersion($upper) && version_compare($minimum, $upper, '>=')) {
        $errors[] = 'before_version musí být vyšší než min_version';
    }

    foreach (['interface', 'evidence'] as $field) {
        $value = $entry->$field ?? null;
        if (!is_string($value) || trim($value) === '') {
            $errors[] = "$field musí obsahovat text";
        }
    }

    if ($dependency) {
        if (!is_bool($entry->required ?? null)) {
            $errors[] = 'required musí být true nebo false';
        }
        $when = property_exists($entry, 'when') ? $entry->when : new stdClass();
        if (!$when instanceof stdClass) {
            $errors[] = 'when musí být objekt';
        } else {
            foreach ($when as $key => $value) {
                if (trim((string) $key) === '' || !is_scalar($value) || (is_float($value) && !is_finite($value))) {
                    $errors[] = "neplatný parametr podmínky $key";
                }
            }
        }
    }
    return $errors;
}

if ($argc > 2 || ($argc === 2 && $argv[1] !== '--example')) {
    fwrite(STDERR, "Použití: php {$argv[0]} [--example]\n");
    exit(2);
}

$example = $argc === 2;
$catalogRoot = dirname(__DIR__) . '/completation';
$source = $example ? null : getcwd();
$path = $example ? "$catalogRoot/compatibility.example.json" : "$source/compatibility.json";
$content = @file_get_contents($path);
if ($content === false) {
    fwrite(STDERR, "$path — soubor nelze načíst\n");
    exit(1);
}
if (str_starts_with($content, "\xEF\xBB\xBF")) {
    $content = substr($content, 3);
}
try {
    $data = json_decode($content, false, 512, JSON_THROW_ON_ERROR);
} catch (JsonException $error) {
    fwrite(STDERR, "$path — {$error->getMessage()}\n");
    exit(1);
}
if (!$data instanceof stdClass) {
    fwrite(STDERR, "$path — kořen JSON musí být objekt\n");
    exit(1);
}

$errors = [];
if (($data->schema_version ?? null) !== 1) {
    $errors[] = 'schema_version musí být 1';
}
$articleId = $data->article_id ?? null;
if (!isArticleId($articleId)) {
    $errors[] = 'article_id musí být řetězec s číselným ID artiklu';
} elseif ($source !== null && preg_match('/\A([0-9]+)_./', basename($source), $matches) === 1
    && $articleId !== $matches[1]) {
    $errors[] = "article_id musí odpovídat adresáři ({$matches[1]})";
}

$catalog = null;
if (!$example) {
    $catalog = [];
    foreach (new DirectoryIterator($catalogRoot) as $directory) {
        if ($directory->isDir() && preg_match('/\A([0-9]+)_./', $directory->getFilename(), $matches) === 1) {
            if (isset($catalog[$matches[1]])) {
                $errors[] = "duplicitní ID artiklu {$matches[1]} v katalogu";
            }
            $catalog[$matches[1]] = $directory->getPathname();
        }
    }
}
foreach (['compatible_with', 'dependencies'] as $field) {
    $entries = property_exists($data, $field) ? $data->$field : ($field === 'dependencies' ? [] : null);
    if (!is_array($entries)) {
        $errors[] = "$field musí být pole";
        continue;
    }
    foreach ($entries as $index => $entry) {
        foreach (checkEntry($entry, $field === 'dependencies', $source, $catalog) as $error) {
            $errors[] = "{$field}[$index] — $error";
        }
    }
}

if ($errors !== []) {
    foreach ($errors as $error) {
        fwrite(STDERR, "$path — $error\n");
    }
    exit(1);
}
echo "Ověřeno $path\n";
