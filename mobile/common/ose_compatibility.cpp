#include "ose_compatibility.hpp"
namespace ose::compatibility {
Content parse_content(std::string_view id) noexcept {
    if (id=="soc") return Content::SoC;
    if (id=="cs") return Content::CS;
    if (id=="cop") return Content::CoP;
    if (id=="coc-1.4.22") return Content::CoC1422;
    if (id=="anomaly") return Content::Anomaly;
    if (id=="ogsr") return Content::OGSR;
    if (id=="gamma") return Content::Gamma;
    if (id=="lost-alpha") return Content::LostAlpha;
    return Content::Unknown;
}
Content from_game_profile(GameProfile p) noexcept {
    switch (p) {
    case GameProfile::ShadowOfChernobyl: return Content::SoC;
    case GameProfile::ClearSky: return Content::CS;
    case GameProfile::CallOfPripyat: return Content::CoP;
    default: return Content::Unknown;
    }
}
Status evaluate(Target target, Content content) noexcept {
    if (target==Target::Android && (content==Content::SoC || content==Content::CS || content==Content::CoP))
        return Status::Experimental;
    if (target==Target::Desktop && (content==Content::CS || content==Content::CoP || content==Content::CoC1422))
        return Status::UpstreamReference;
    return Status::NotIntegrated;
}
const char* status_id(Status status) noexcept {
    switch (status) {
    case Status::Experimental: return "experimental";
    case Status::UpstreamReference: return "upstream-reference";
    default: return "not-integrated";
    }
}
}
