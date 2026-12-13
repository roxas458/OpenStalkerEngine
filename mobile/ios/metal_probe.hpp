#pragma once
namespace xrmobile {
struct MetalCapabilities {
    bool device_available;
    bool command_queue_available;
};
MetalCapabilities probe_metal() noexcept;
}
