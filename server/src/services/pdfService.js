const pdfParse = require('pdf-parse');

async function extractText(buffer) {
  const data = await pdfParse(buffer);
  return {
    text: (data.text || '').trim(),
    pages: data.numpages || 0,
  };
}

module.exports = { extractText };
