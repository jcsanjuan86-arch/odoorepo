/** Small Code 128 (set B) generator: receipt numbers print as a barcode any handheld scanner reads. */
const PATTERNS = (
    "212222 222122 222221 121223 121322 131222 122213 122312 132212 221213 " +
    "221312 231212 112232 122132 122231 113222 123122 123221 223211 221132 " +
    "221231 213212 223112 312131 311222 321122 321221 312212 322112 322211 " +
    "212123 212321 232121 111323 131123 131321 112313 132113 132311 211313 " +
    "231113 231311 112133 112331 132131 113123 113321 133121 313121 211331 " +
    "231131 213113 213311 213131 311123 311321 331121 312113 312311 332111 " +
    "314111 221411 431111 111224 111422 121124 121421 141122 141221 112214 " +
    "112412 122114 122411 142112 142211 241211 221114 413111 241112 134111 " +
    "111242 121142 121241 114212 124112 124211 411212 421112 421211 212141 " +
    "214121 412121 111143 111341 131141 114113 114311 411113 411311 113141 " +
    "114131 311141 411131 211412 211214 211232 2331112"
).split(" ");
const START_B = 104;
const STOP = 106;

/** Bar/space widths (in modules) for `text`, or null if it has characters set B cannot encode. */
export function code128Widths(text) {
    const codes = [START_B];
    for (const char of String(text)) {
        const value = char.charCodeAt(0) - 32;
        if (value < 0 || value > 94) {
            return null;
        }
        codes.push(value);
    }
    const checksum = codes.reduce((sum, code, index) => sum + code * (index || 1), 0) % 103;
    codes.push(checksum, STOP);
    return codes.flatMap((code) => [...PATTERNS[code]].map(Number));
}

/** PNG data URL of the barcode (a PNG prints reliably on the receipt printers). */
export function code128DataUrl(text, { module = 2, height = 60, quiet = 10 } = {}) {
    const widths = code128Widths(text);
    if (!widths) {
        return false;
    }
    const total = widths.reduce((a, b) => a + b, 0) + quiet * 2;
    const canvas = document.createElement("canvas");
    canvas.width = total * module;
    canvas.height = height;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#000";
    let x = quiet;
    widths.forEach((width, index) => {
        if (index % 2 === 0) {
            ctx.fillRect(x * module, 0, width * module, height);
        }
        x += width;
    });
    return canvas.toDataURL("image/png");
}
