#include "ose_compatibility.hpp"
using namespace ose::compatibility;
int main() {
    if (parse_content("coc-1.4.22") != Content::CoC1422 ||
        parse_content("coc") != Content::Unknown ||
        from_game_profile(ose::GameProfile::CallOfPripyat) != Content::CoP) return 1;
    if (evaluate(Target::Android,Content::SoC) != Status::Experimental ||
        evaluate(Target::Android,Content::Anomaly) != Status::NotIntegrated ||
        evaluate(Target::Desktop,Content::CoC1422) != Status::UpstreamReference ||
        evaluate(Target::Desktop,Content::SoC) != Status::NotIntegrated ||
        evaluate(Target::IOS,Content::CoP) != Status::NotIntegrated) return 2;
    return 0;
}
