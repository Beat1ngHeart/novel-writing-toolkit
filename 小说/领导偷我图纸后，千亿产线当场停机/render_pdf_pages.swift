import AppKit
import Foundation
import PDFKit

guard CommandLine.arguments.count >= 3 else {
    fputs("usage: swift render_pdf_pages.swift input.pdf output_dir\n", stderr)
    exit(2)
}

let pdfURL = URL(fileURLWithPath: CommandLine.arguments[1])
let outURL = URL(fileURLWithPath: CommandLine.arguments[2], isDirectory: true)
try FileManager.default.createDirectory(at: outURL, withIntermediateDirectories: true)

guard let doc = PDFDocument(url: pdfURL) else {
    fputs("failed to open pdf\n", stderr)
    exit(1)
}

let scale: CGFloat = 1.8
for index in 0..<doc.pageCount {
    guard let page = doc.page(at: index) else { continue }
    let bounds = page.bounds(for: .mediaBox)
    let pixelWidth = Int((bounds.width * scale).rounded())
    let pixelHeight = Int((bounds.height * scale).rounded())

    guard let rep = NSBitmapImageRep(
        bitmapDataPlanes: nil,
        pixelsWide: pixelWidth,
        pixelsHigh: pixelHeight,
        bitsPerSample: 8,
        samplesPerPixel: 4,
        hasAlpha: true,
        isPlanar: false,
        colorSpaceName: .deviceRGB,
        bytesPerRow: 0,
        bitsPerPixel: 0
    ) else {
        fputs("failed to create bitmap for page \(index + 1)\n", stderr)
        exit(1)
    }

    guard let context = NSGraphicsContext(bitmapImageRep: rep) else {
        fputs("failed to create graphics context for page \(index + 1)\n", stderr)
        exit(1)
    }

    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = context
    context.cgContext.setFillColor(NSColor.white.cgColor)
    context.cgContext.fill(CGRect(x: 0, y: 0, width: CGFloat(pixelWidth), height: CGFloat(pixelHeight)))
    context.cgContext.saveGState()
    context.cgContext.scaleBy(x: scale, y: scale)
    page.draw(with: .mediaBox, to: context.cgContext)
    context.cgContext.restoreGState()
    NSGraphicsContext.restoreGraphicsState()

    guard let png = rep.representation(using: .png, properties: [:]) else {
        fputs("failed to encode page \(index + 1)\n", stderr)
        exit(1)
    }

    let name = String(format: "page-%03d.png", index + 1)
    try png.write(to: outURL.appendingPathComponent(name))
}

print("rendered \(doc.pageCount) pages")
