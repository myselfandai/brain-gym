// QR-Code als SVG-Pfad mit macOS CoreImage erzeugen: osascript -l JavaScript tools/make_qr.js <url>
ObjC.import('CoreImage'); ObjC.import('AppKit');
function run(argv) {
  const f = $.CIFilter.filterWithName('CIQRCodeGenerator');
  f.setValueForKey($(argv[0]).dataUsingEncoding($.NSUTF8StringEncoding), 'inputMessage');
  f.setValueForKey($('M'), 'inputCorrectionLevel');
  const rep = $.NSBitmapImageRep.alloc.initWithCIImage(f.outputImage);
  const n = rep.pixelsWide;
  let d = '';
  for (let y = 0; y < n; y++) for (let x = 0; x < n; ) {
    if (rep.colorAtXY(x, y).brightnessComponent < 0.5) { const s = x; while (x < n && rep.colorAtXY(x, y).brightnessComponent < 0.5) x++; d += `M${s} ${y}h${x - s}v1h-${x - s}z`; }
    else x++;
  }
  return n + '\n' + d;
}
