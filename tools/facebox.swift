// Prints "<path> <minX> <minY-from-top> <width> <height>" (fractions of the image) for the largest face, via Apple Vision.
import Vision
import AppKit
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print(path, "noimg"); continue }
    let req = VNDetectFaceRectanglesRequest()
    try? VNImageRequestHandler(cgImage: cg).perform([req])
    let faces = (req.results ?? []).sorted { $0.boundingBox.width > $1.boundingBox.width }
    if let f = faces.first {
        let b = f.boundingBox
        print(path, String(format: "%.4f %.4f %.4f %.4f", b.minX, 1 - b.maxY, b.width, b.height))
    } else { print(path, "none") }
}
