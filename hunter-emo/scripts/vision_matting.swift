import Foundation
import Vision
import CoreImage
import AppKit

let args = CommandLine.arguments
guard args.count >= 3 else {
    fputs("Usage: vision_matting <input_image> <output_rgba_png>\n", stderr)
    exit(1)
}

let inputPath = args[1]
let outputPath = args[2]

guard let inputImage = CIImage(contentsOf: URL(fileURLWithPath: inputPath)) else {
    fputs("Failed to load input image: \(inputPath)\n", stderr)
    exit(2)
}

let request = VNGenerateForegroundInstanceMaskRequest()
let handler = VNImageRequestHandler(ciImage: inputImage, options: [:])
do {
    try handler.perform([request])
} catch {
    fputs("Vision perform error: \(error)\n", stderr)
    exit(3)
}

guard let result = request.results?.first else {
    fputs("No foreground instance found in \(inputPath)\n", stderr)
    exit(4)
}

do {
    let maskPixelBuffer = try result.generateScaledMaskForImage(forInstances: result.allInstances, from: handler)
    let maskImage = CIImage(cvPixelBuffer: maskPixelBuffer)

    let blend = CIFilter(name: "CIBlendWithMask")!
    blend.setValue(inputImage, forKey: kCIInputImageKey)
    blend.setValue(CIImage.empty(), forKey: kCIInputBackgroundImageKey)
    blend.setValue(maskImage, forKey: kCIInputMaskImageKey)

    guard let outputCI = blend.outputImage else { exit(5) }
    let context = CIContext()
    guard let cgImage = context.createCGImage(outputCI, from: inputImage.extent) else { exit(6) }
    let bitmapRep = NSBitmapImageRep(cgImage: cgImage)
    guard let pngData = bitmapRep.representation(using: .png, properties: [:]) else { exit(7) }
    try pngData.write(to: URL(fileURLWithPath: outputPath))
} catch {
    fputs("Mask export error: \(error)\n", stderr)
    exit(8)
}
