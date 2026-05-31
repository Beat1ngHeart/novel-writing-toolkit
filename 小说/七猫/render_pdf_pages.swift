import AppKit
import Foundation
import PDFKit

guard CommandLine.arguments.count >= 3 else {
    fputs("Usage: render_pdf_pages.swift input.pdf output_dir [scale]\n", stderr)
    exit(2)
}

let input = URL(fileURLWithPath: CommandLine.arguments[1])
let outputDir = URL(fileURLWithPath: CommandLine.arguments[2], isDirectory: true)
let scale = CommandLine.arguments.count >= 4 ? Double(CommandLine.arguments[3]) ?? 2.0 : 2.0

try FileManager.default.createDirectory(at: outputDir, withIntermediateDirectories: true)

guard let document = PDFDocument(url: input) else {
    fputs("Could not open PDF: \(input.path)\n", stderr)
    exit(1)
}

for index in 0..<document.pageCount {
    guard let page = document.page(at: index) else { continue }
    let box = page.bounds(for: .mediaBox)
    let target = NSSize(width: box.width * scale, height: box.height * scale)
    let image = page.thumbnail(of: target, for: .mediaBox)
    guard let tiff = image.tiffRepresentation,
          let rep = NSBitmapImageRep(data: tiff),
          let png = rep.representation(using: .png, properties: [:]) else {
        fputs("Could not render page \(index + 1)\n", stderr)
        exit(1)
    }
    let filename = String(format: "page-%03d.png", index + 1)
    try png.write(to: outputDir.appendingPathComponent(filename))
}

print("Rendered \(document.pageCount) pages")
