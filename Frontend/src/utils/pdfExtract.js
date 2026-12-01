const MAX_EXTRACTED_CHARS = 580000;

/**
 * Lazily load pdfjs-dist in the browser and extract text per page.
 * Keeps large PDFs (> 4.2 MB) working under Vercel's 4.5 MB request limit.
 */
export async function extractPdfPagesInBrowser(file) {
  const [pdfjsLib, workerModule] = await Promise.all([
    import('pdfjs-dist'),
    import('pdfjs-dist/build/pdf.worker.min.mjs?url'),
  ]);

  pdfjsLib.GlobalWorkerOptions.workerSrc = workerModule.default;

  const buffer = await file.arrayBuffer();
  const loadingTask = pdfjsLib.getDocument({ data: new Uint8Array(buffer) });
  const pdf = await loadingTask.promise;

  const pages = [];
  let totalChars = 0;
  let truncated = false;

  try {
    for (let pageNum = 1; pageNum <= pdf.numPages; pageNum++) {
      const page = await pdf.getPage(pageNum);
      const textContent = await page.getTextContent();
      const text = textContent.items
        .map((item) => (typeof item.str === 'string' ? item.str : ''))
        .join(' ')
        .replace(/\s+/g, ' ')
        .trim();

      if (!text) continue;

      if (totalChars + text.length > MAX_EXTRACTED_CHARS) {
        const remaining = MAX_EXTRACTED_CHARS - totalChars;
        if (remaining > 100) {
          pages.push({ page: pageNum, text: text.slice(0, remaining) });
        }
        truncated = true;
        break;
      }

      totalChars += text.length;
      pages.push({ page: pageNum, text });
    }
  } finally {
    await pdf.destroy();
  }

  return { pages, totalPages: pdf.numPages, totalChars, truncated };
}
