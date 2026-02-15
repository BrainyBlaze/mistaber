/**
 * YAML export using js-yaml.
 *
 * Converts structured data to YAML format for export.
 * Useful for machine-readable exports that are also human-readable.
 */

import yaml from "js-yaml";
import { downloadFile } from "./download";

export function exportAsYAML(data: unknown, filename: string): void {
  const yamlString = yaml.dump(data, {
    indent: 2,
    lineWidth: 120,
    noRefs: true,
    sortKeys: true,
  });
  const blob = new Blob([yamlString], { type: "text/yaml;charset=utf-8" });
  downloadFile(
    blob,
    filename.endsWith(".yaml") ? filename : `${filename}.yaml`,
  );
}
