/**
 * PDF export using jsPDF.
 *
 * Generates formatted PDF reports for:
 * - Session validation reports (checklist, evidence)
 * - Coverage summary reports
 * - Query results reports
 */

// jsPDF and jspdf-autotable are loaded dynamically to avoid bundling ~420 kB
// upfront. They are fetched on first export click.
async function loadPdfLibs() {
  const [{ jsPDF }, { default: autoTable }] = await Promise.all([
    import("jspdf"),
    import("jspdf-autotable"),
  ]);
  return { jsPDF, autoTable };
}

interface SessionExportData {
  id: string;
  reference: string;
  status: string;
  created_at: string;
  checklist: Array<{
    id: string;
    category: string;
    label: string;
    description: string;
    signed: boolean;
    signed_at: string | null;
    evidence: string | null;
  }>;
  notes: string | null;
}

interface CoverageExportData {
  progress: {
    total_simanim: number;
    encoded_simanim: number;
    total_seifim: number;
    approved_seifim: number;
    in_review_seifim: number;
    in_progress_seifim: number;
  };
  quality_metrics: {
    test_coverage: number;
    avg_tests_per_seif: number;
    machloket_per_seif: number;
  };
  sections: Array<{
    name: string;
    range: string;
    progress_pct: number;
    siman_count: number;
  }>;
}

interface QueryExportData {
  pattern: string;
  world: string;
  results: unknown[];
  count: number;
  timestamp: string;
}

export async function exportSessionPDF(data: SessionExportData): Promise<void> {
  const { jsPDF, autoTable } = await loadPdfLibs();
  const doc = new jsPDF();

  // Title
  doc.setFontSize(18);
  doc.text("Validation Report", 14, 20);

  // Reference info
  doc.setFontSize(12);
  doc.text(`Reference: ${data.reference}`, 14, 32);
  doc.text(`Status: ${data.status.toUpperCase()}`, 14, 40);
  doc.text(`Session: ${data.id}`, 14, 48);
  doc.text(`Created: ${new Date(data.created_at).toLocaleString()}`, 14, 56);

  if (data.notes) {
    doc.text(`Notes: ${data.notes}`, 14, 64);
  }

  // Checklist table
  doc.setFontSize(14);
  doc.text("Checklist", 14, 76);

  const categories = ["halachic", "technical", "testing", "quality"];
  const categoryLabels: Record<string, string> = {
    halachic: "Halachic Accuracy",
    technical: "Technical Accuracy",
    testing: "Testing",
    quality: "Quality",
  };

  let yOffset = 82;

  for (const cat of categories) {
    const items = data.checklist.filter((c) => c.category === cat);
    if (items.length === 0) continue;

    autoTable(doc, {
      startY: yOffset,
      head: [
        [
          {
            content: categoryLabels[cat] || cat,
            colSpan: 4,
            styles: { halign: "left" },
          },
        ],
        ["ID", "Item", "Status", "Evidence"],
      ],
      body: items.map((item) => [
        item.id,
        item.label,
        item.signed
          ? `Signed ${item.signed_at ? new Date(item.signed_at).toLocaleDateString() : ""}`
          : "Pending",
        item.evidence || "-",
      ]),
      theme: "grid",
      styles: { fontSize: 9 },
      headStyles: { fillColor: [51, 65, 85] },
    });

    yOffset =
      (doc as unknown as { lastAutoTable: { finalY: number } }).lastAutoTable
        .finalY + 8;
  }

  // Summary
  const signedCount = data.checklist.filter((c) => c.signed).length;
  const totalCount = data.checklist.length;
  doc.setFontSize(10);
  doc.text(
    `Completion: ${signedCount}/${totalCount} (${totalCount > 0 ? Math.round((signedCount / totalCount) * 100) : 0}%)`,
    14,
    yOffset + 4,
  );

  // Footer on all pages
  const pageCount = doc.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    doc.setFontSize(8);
    doc.text(
      `Mistaber Validator Dashboard - ${new Date().toISOString()}`,
      14,
      doc.internal.pageSize.height - 10,
    );
    doc.text(
      `Page ${i} of ${pageCount}`,
      doc.internal.pageSize.width - 40,
      doc.internal.pageSize.height - 10,
    );
  }

  doc.save(
    `validation-report-${data.reference.replace(/[^a-zA-Z0-9]/g, "-")}.pdf`,
  );
}

export async function exportCoveragePDF(
  data: CoverageExportData,
): Promise<void> {
  const { jsPDF, autoTable } = await loadPdfLibs();
  const doc = new jsPDF();

  doc.setFontSize(18);
  doc.text("Coverage Report", 14, 20);

  doc.setFontSize(12);
  doc.text(`Generated: ${new Date().toLocaleString()}`, 14, 30);

  // Overall progress
  doc.setFontSize(14);
  doc.text("Overall Progress", 14, 44);

  autoTable(doc, {
    startY: 50,
    head: [["Metric", "Value"]],
    body: [
      [
        "Total Simanim",
        `${data.progress.encoded_simanim}/${data.progress.total_simanim}`,
      ],
      ["Approved Seifim", String(data.progress.approved_seifim)],
      ["In Review", String(data.progress.in_review_seifim)],
      ["In Progress", String(data.progress.in_progress_seifim)],
      [
        "Encoding Rate",
        `${data.progress.total_simanim > 0 ? Math.round((data.progress.encoded_simanim / data.progress.total_simanim) * 100) : 0}%`,
      ],
    ],
    theme: "striped",
    headStyles: { fillColor: [51, 65, 85] },
  });

  let y =
    (doc as unknown as { lastAutoTable: { finalY: number } }).lastAutoTable
      .finalY + 12;

  // Quality metrics
  doc.setFontSize(14);
  doc.text("Quality Metrics", 14, y);

  autoTable(doc, {
    startY: y + 6,
    head: [["Metric", "Value"]],
    body: [
      ["Test Coverage", `${data.quality_metrics.test_coverage}%`],
      ["Avg Tests/Seif", String(data.quality_metrics.avg_tests_per_seif)],
      ["Machloket/Seif", String(data.quality_metrics.machloket_per_seif)],
    ],
    theme: "striped",
    headStyles: { fillColor: [51, 65, 85] },
  });

  y =
    (doc as unknown as { lastAutoTable: { finalY: number } }).lastAutoTable
      .finalY + 12;

  // Section progress
  if (data.sections.length > 0) {
    doc.setFontSize(14);
    doc.text("Section Progress", 14, y);

    autoTable(doc, {
      startY: y + 6,
      head: [["Section", "Range", "Progress", "Simanim"]],
      body: data.sections.map((s) => [
        s.name,
        s.range,
        `${s.progress_pct}%`,
        String(s.siman_count),
      ]),
      theme: "striped",
      headStyles: { fillColor: [51, 65, 85] },
    });
  }

  doc.save(`coverage-report-${new Date().toISOString().slice(0, 10)}.pdf`);
}

export async function exportQueryPDF(data: QueryExportData): Promise<void> {
  const { jsPDF, autoTable } = await loadPdfLibs();
  const doc = new jsPDF();

  doc.setFontSize(18);
  doc.text("Query Results", 14, 20);

  doc.setFontSize(12);
  doc.text(`Pattern: ${data.pattern}`, 14, 32);
  doc.text(`World: ${data.world}`, 14, 40);
  doc.text(`Results: ${data.count}`, 14, 48);
  doc.text(`Time: ${new Date(data.timestamp).toLocaleString()}`, 14, 56);

  // Results as table if structured
  if (data.results.length > 0 && typeof data.results[0] === "object") {
    const keys = Object.keys(data.results[0] as Record<string, unknown>);

    autoTable(doc, {
      startY: 66,
      head: [keys],
      body: data.results.map((r) =>
        keys.map((k) => String((r as Record<string, unknown>)[k] ?? "")),
      ),
      theme: "grid",
      styles: { fontSize: 9 },
      headStyles: { fillColor: [51, 65, 85] },
    });
  } else {
    doc.setFontSize(10);
    doc.text(JSON.stringify(data.results, null, 2), 14, 66);
  }

  doc.save(`query-results-${new Date().toISOString().slice(0, 10)}.pdf`);
}

interface TestsExportData {
  reference: string | null;
  total: number;
  passed: number;
  failed: number;
  skipped: number;
  pass_rate: number;
  results: Array<{
    test_id: string;
    passed: boolean;
    category?: string;
    diagnosis?: string | null;
  }>;
}

export async function exportTestsPDF(data: TestsExportData): Promise<void> {
  const { jsPDF, autoTable } = await loadPdfLibs();
  const doc = new jsPDF();

  doc.setFontSize(18);
  doc.text("Test Results Report", 14, 20);

  doc.setFontSize(12);
  doc.text(`Reference: ${data.reference || "All references"}`, 14, 32);
  doc.text(`Generated: ${new Date().toLocaleString()}`, 14, 40);

  // Summary
  doc.setFontSize(14);
  doc.text("Summary", 14, 54);

  autoTable(doc, {
    startY: 60,
    head: [["Metric", "Value"]],
    body: [
      ["Total Tests", String(data.total)],
      ["Passed", String(data.passed)],
      ["Failed", String(data.failed)],
      ["Skipped", String(data.skipped)],
      ["Pass Rate", `${data.pass_rate.toFixed(1)}%`],
    ],
    theme: "striped",
    headStyles: { fillColor: [51, 65, 85] },
  });

  const y =
    (doc as unknown as { lastAutoTable: { finalY: number } }).lastAutoTable
      .finalY + 12;

  // Results table
  if (data.results.length > 0) {
    doc.setFontSize(14);
    doc.text("Test Results", 14, y);

    autoTable(doc, {
      startY: y + 6,
      head: [["Test ID", "Status", "Category", "Diagnosis"]],
      body: data.results.map((r) => [
        r.test_id,
        r.passed ? "PASS" : "FAIL",
        r.category || "-",
        r.diagnosis || "-",
      ]),
      theme: "grid",
      styles: { fontSize: 8 },
      headStyles: { fillColor: [51, 65, 85] },
      columnStyles: {
        0: { cellWidth: 50 },
        1: { cellWidth: 20 },
        2: { cellWidth: 30 },
        3: { cellWidth: "auto" },
      },
    });
  }

  // Footer on all pages
  const pageCount = doc.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    doc.setFontSize(8);
    doc.text(
      `Mistaber Validator Dashboard - ${new Date().toISOString()}`,
      14,
      doc.internal.pageSize.height - 10,
    );
    doc.text(
      `Page ${i} of ${pageCount}`,
      doc.internal.pageSize.width - 40,
      doc.internal.pageSize.height - 10,
    );
  }

  const ref = data.reference?.replace(/[^a-zA-Z0-9]/g, "-") || "all";
  doc.save(`test-report-${ref}-${new Date().toISOString().slice(0, 10)}.pdf`);
}
