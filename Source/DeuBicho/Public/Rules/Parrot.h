#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

// DEU BICHO! — Gabriel Teodoro / GATEON Games
// O papagaio. It keeps a few seconds of whoever is playing, and says them again in the dark. It does not know what was said, only when: a scream, a call
// from the cage, or talk. Only for who said yes, only in memory, and it forgets everything when the night ends. Nothing in here ever touches the disk.
namespace deubicho {
enum class ETake : std::uint8_t { Talk, Plea, Scream, Count };
struct FTake { std::vector<std::int16_t> wave; ETake kind=ETake::Talk; };

class FParrot {
public:
  static constexpr int Rate=16000,Block=Rate/50,Least=Rate/2,Most=Rate*3,Hang=18,Before=6,Keep=3; // Hang, Before: blocks of 20 ms. Keep: of each kind
  static constexpr double Open=650,Close=380,Loud=5200;

  // Whatever the microphone gave since the last time. True when a new take was kept: it is Last().
  bool Hear(const std::int16_t* wave,int count,bool caught) {
    bool kept=false;
    for (int i=0;i<count;++i) { part.push_back(wave[i]); if (int(part.size())==Block) { kept|=Chew(caught); part.clear(); } }
    return kept;
  }
  void Forget() { *this=FParrot{}; }
  void Store(FTake take) { auto& all=takes[int(take.kind)]; if (int(all.size())>=Keep) all.erase(all.begin()); all.push_back(std::move(take)); } // also what a friend's machine sent
  bool Any() const { for (const auto& all:takes) if (!all.empty()) return true; return false; }
  const FTake& Last() const { return takes[int(newest)].back(); }
  // One of this kind. Without any: the closest to a cry for help there is.
  const FTake* Pick(ETake kind,unsigned dice) const {
    for (const ETake k:{kind,ETake::Scream,ETake::Plea,ETake::Talk}) if (const auto& all=takes[int(k)]; !all.empty()) return &all[dice%all.size()];
    return nullptr;
  }

  // Across the net: 8 kHz and one byte a sample (mu-law), 24 KB at most.
  static std::vector<std::uint8_t> Pack(const std::vector<std::int16_t>& wave) {
    std::vector<std::uint8_t> out;
    for (std::size_t i=0;i+1<wave.size() && i<std::size_t(Most);i+=2) {
      const double x=(double(wave[i])+wave[i+1])/65536,y=std::copysign(std::log1p(255*std::fabs(x))/std::log(256.),x);
      out.push_back(std::uint8_t(std::lround((y+1)*127.5)));
    }
    return out;
  }
  static std::vector<std::int16_t> Unpack(const std::uint8_t* bytes,int count) {
    std::vector<std::int16_t> out;
    double was=0;
    for (int i=0;i<count;++i) {
      const double y=bytes[i]/127.5-1,x=std::copysign((std::exp(std::fabs(y)*std::log(256.))-1)/255,y)*32767;
      out.push_back(std::int16_t((was+x)/2)); out.push_back(std::int16_t(x)); was=x;
    }
    return out;
  }
  // How it comes back: behind a wall, always as loud, and cut when somebody makes it stop. stop: how much of it is heard.
  static std::vector<std::int16_t> Ghost(const std::vector<std::int16_t>& wave,double stop=1) {
    std::vector<std::int16_t> out(wave.begin(),wave.begin()+std::ptrdiff_t(wave.size()*std::clamp(stop,0.,1.)));
    double low=0,peak=1;
    std::vector<double> soft(out.size());
    for (std::size_t i=0;i<out.size();++i) { low+=(out[i]-low)*.58; soft[i]=low; peak=std::max(peak,std::fabs(low)); }
    const std::size_t rise=Rate/100,fall=stop<1 ? Rate/80 : Rate/12;
    for (std::size_t i=0;i<out.size();++i) out[i]=std::int16_t(soft[i]*21000/peak*std::min({1.,double(i)/rise,double(out.size()-1-i)/fall}));
    return out;
  }

private:
  bool Chew(bool caught) {
    double sum=0;
    for (const auto s:part) sum+=double(s)*s;
    const double rms=std::sqrt(sum/Block);
    if (!open) {
      head.insert(head.end(),part.begin(),part.end());
      if (int(head.size())>Before*Block) head.erase(head.begin(),head.end()-Before*Block);
      if (rms<Open) return false;
      open=true; wave=head; head.clear(); quiet=0; loud=0; plea=caught;
    } else wave.insert(wave.end(),part.begin(),part.end());
    quiet=rms<Close ? quiet+1 : 0;
    loud=std::max(loud,rms);
    if (quiet<Hang && int(wave.size())<Most) return false;
    open=false;
    wave.resize(std::min<std::size_t>(Most,wave.size()-std::size_t(std::max(0,quiet-4))*Block)); // the silence at the end stays out
    if (int(wave.size())<Least) return false;
    newest=loud>=Loud ? ETake::Scream : plea ? ETake::Plea : ETake::Talk;
    Store({std::move(wave),newest});
    wave={};
    return true;
  }
  std::vector<FTake> takes[int(ETake::Count)];
  std::vector<std::int16_t> part,head,wave;
  bool open=false,plea=false;
  int quiet=0;
  double loud=0;
  ETake newest=ETake::Talk;
};
} // namespace deubicho
