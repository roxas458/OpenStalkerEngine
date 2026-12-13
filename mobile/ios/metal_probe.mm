#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include "metal_probe.hpp"

namespace xrmobile {
MetalCapabilities probe_metal() noexcept {
    @autoreleasepool {
        id<MTLDevice> device = MTLCreateSystemDefaultDevice();
        if (!device) return {false, false};
        id<MTLCommandQueue> queue = [device newCommandQueue];
        return {true, queue != nil};
    }
}
}
