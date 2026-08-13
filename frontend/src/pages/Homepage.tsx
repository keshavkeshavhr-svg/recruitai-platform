import { Link } from 'react-router-dom';
import { 
  FiCheckCircle, 
  FiShield, 
  FiZap, 
  FiUsers, 
  FiTrendingUp,
  FiLock,
  FiClock,
  FiTarget,
  FiAward,
  FiArrowRight,
  FiStar,
  FiGlobe,
  FiCpu,
  FiBarChart,
  FiLayers,
  FiCommand
} from 'react-icons/fi';

export default function Homepage() {
  return (
    <div className="min-h-screen bg-[#fcfbfa]">
      {/* Sophisticated Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 border-b border-[#e8e5e1] bg-[#fcfbfa]/95 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-[#2b1f13] rounded-lg flex items-center justify-center">
                <FiLayers className="text-[#f4ebdd]" size={18} />
              </div>
              <span className="text-[20px] font-medium text-[#2b1f13] tracking-tight">
                RecruitAI
              </span>
            </div>
            
            <div className="hidden md:flex items-center gap-8">
              <a href="#features" className="text-[15px] text-[#6b5e52] hover:text-[#2b1f13] transition-colors">
                Features
              </a>
              <a href="#how-it-works" className="text-[15px] text-[#6b5e52] hover:text-[#2b1f13] transition-colors">
                How it works
              </a>
              <a href="#security" className="text-[15px] text-[#6b5e52] hover:text-[#2b1f13] transition-colors">
                Security
              </a>
              <Link 
                to="/recruiter/login" 
                className="text-[15px] text-[#6b5e52] hover:text-[#2b1f13] transition-colors"
              >
                Sign in
              </Link>
              <Link 
                to="/recruiter/register" 
                className="inline-flex items-center gap-2 bg-[#2b1f13] text-[#f4ebdd] px-4 py-2 rounded-lg hover:bg-[#1a1410] transition-all text-[15px] font-medium"
              >
                Get started
                <FiArrowRight size={16} />
              </Link>
            </div>

            <div className="md:hidden">
              <Link 
                to="/recruiter/register" 
                className="text-[15px] bg-[#2b1f13] text-[#f4ebdd] px-4 py-2 rounded-lg"
              >
                Start
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section - Claude-inspired */}
      <section className="pt-32 pb-24 px-6">
        <div className="max-w-7xl mx-auto">
          <div className="max-w-3xl mx-auto text-center space-y-8">
            {/* Badge */}
            <div className="inline-flex items-center gap-2 border border-[#d4cdc3] bg-white px-4 py-2 rounded-full text-[13px] text-[#6b5e52] font-medium">
              <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
              <span>AI-powered recruitment platform</span>
            </div>
            
            {/* Main Headline */}
            <h1 className="text-[56px] md:text-[72px] font-[550] text-[#2b1f13] leading-[1.1] tracking-[-0.02em]">
              Find the right talent,
              <br />
              <span className="text-[#6b5e52]">faster</span>
            </h1>
            
            {/* Subheadline */}
            <p className="text-[20px] text-[#6b5e52] leading-relaxed max-w-2xl mx-auto">
              Intelligent screening, ranking, and insights powered by advanced AI. 
              Transform your recruitment process with technology that understands what you need.
            </p>
            
            {/* CTA Buttons */}
            <div className="flex flex-col sm:flex-row gap-4 justify-center pt-4">
              <Link 
                to="/recruiter/register"
                className="inline-flex items-center justify-center gap-2 bg-[#2b1f13] text-[#f4ebdd] px-6 py-3.5 rounded-lg hover:bg-[#1a1410] transition-all text-[15px] font-medium"
              >
                Start screening for free
                <FiArrowRight size={18} />
              </Link>
              <Link 
                to="/recruiter/login"
                className="inline-flex items-center justify-center gap-2 border-2 border-[#d4cdc3] text-[#2b1f13] px-6 py-3.5 rounded-lg hover:border-[#b8afa3] hover:bg-white transition-all text-[15px] font-medium"
              >
                View demo
              </Link>
            </div>

            {/* Social Proof */}
            <div className="flex items-center justify-center gap-8 pt-12 text-center">
              <div>
                <div className="text-[28px] font-[550] text-[#2b1f13]">500+</div>
                <div className="text-[13px] text-[#9b8f7e]">Recruiters</div>
              </div>
              <div className="w-px h-8 bg-[#e8e5e1]"></div>
              <div>
                <div className="text-[28px] font-[550] text-[#2b1f13]">10,000+</div>
                <div className="text-[13px] text-[#9b8f7e]">Candidates screened</div>
              </div>
              <div className="w-px h-8 bg-[#e8e5e1]"></div>
              <div>
                <div className="text-[28px] font-[550] text-[#2b1f13]">98%</div>
                <div className="text-[13px] text-[#9b8f7e]">Accuracy</div>
              </div>
            </div>
          </div>

          {/* Product Screenshot/Demo */}
          <div className="mt-20 max-w-5xl mx-auto">
            <div className="relative">
              <div className="absolute inset-0 bg-gradient-to-t from-[#fcfbfa] via-transparent to-transparent z-10"></div>
              <div className="border border-[#e8e5e1] rounded-2xl overflow-hidden bg-white shadow-2xl shadow-black/5">
                {/* Mock Interface */}
                <div className="border-b border-[#e8e5e1] px-6 py-4 bg-[#f8f6f3]">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-[#d4cdc3]"></div>
                    <div className="w-3 h-3 rounded-full bg-[#d4cdc3]"></div>
                    <div className="w-3 h-3 rounded-full bg-[#d4cdc3]"></div>
                  </div>
                </div>
                <div className="p-8 space-y-6">
                  <div className="flex items-center justify-between pb-4 border-b border-[#e8e5e1]">
                    <div>
                      <div className="text-[13px] text-[#9b8f7e] mb-1">Screening Analysis</div>
                      <div className="text-[20px] font-[550] text-[#2b1f13]">Senior Python Engineer</div>
                    </div>
                    <div className="px-3 py-1.5 bg-emerald-50 border border-emerald-200 rounded-lg">
                      <span className="text-[13px] font-medium text-emerald-700">Active</span>
                    </div>
                  </div>
                  
                  {/* Mock Results */}
                  <div className="grid gap-4">
                    {[
                      { name: 'Sarah Chen', score: 94, color: 'emerald' },
                      { name: 'Michael Rodriguez', score: 89, color: 'blue' },
                      { name: 'Emily Watson', score: 86, color: 'indigo' }
                    ].map((candidate, i) => (
                      <div key={i} className="flex items-center justify-between p-4 border border-[#e8e5e1] rounded-lg hover:border-[#d4cdc3] transition-colors">
                        <div className="flex items-center gap-4">
                          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-gray-200 to-gray-300 flex items-center justify-center text-[14px] font-medium text-gray-700">
                            {candidate.name.charAt(0)}
                          </div>
                          <div>
                            <div className="text-[15px] font-medium text-[#2b1f13]">{candidate.name}</div>
                            <div className="text-[13px] text-[#9b8f7e]">5+ years experience</div>
                          </div>
                        </div>
                        <div className="flex items-center gap-4">
                          <div className="text-right">
                            <div className="text-[20px] font-[550] text-[#2b1f13]">{candidate.score}</div>
                            <div className="text-[11px] text-[#9b8f7e]">Match score</div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-24 px-6 border-t border-[#e8e5e1]">
        <div className="max-w-7xl mx-auto">
          <div className="max-w-2xl mb-16">
            <div className="text-[13px] text-[#9b8f7e] mb-4 font-medium">CAPABILITIES</div>
            <h2 className="text-[40px] font-[550] text-[#2b1f13] leading-tight tracking-[-0.01em] mb-4">
              Everything you need to hire smarter
            </h2>
            <p className="text-[17px] text-[#6b5e52] leading-relaxed">
              Advanced tools designed to streamline your entire recruitment workflow, 
              from screening to final selection.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            {[
              {
                icon: <FiCpu size={24} />,
                title: 'Intelligent screening',
                description: 'AI-powered analysis of resumes against job requirements with contextual understanding and semantic matching.'
              },
              {
                icon: <FiTrendingUp size={24} />,
                title: 'Smart ranking',
                description: 'Automatically prioritize candidates based on skills, experience, and cultural alignment metrics.'
              },
              {
                icon: <FiBarChart size={24} />,
                title: 'Deep insights',
                description: 'Comprehensive analytics and reporting to make confident, data-driven hiring decisions.'
              },
              {
                icon: <FiShield size={24} />,
                title: 'Bias mitigation',
                description: 'Built-in fairness filters ensure objective evaluation and diverse candidate consideration.'
              },
              {
                icon: <FiZap size={24} />,
                title: 'Instant results',
                description: 'Process hundreds of applications in seconds. Reduce screening time by 90% or more.'
              },
              {
                icon: <FiGlobe size={24} />,
                title: 'Universal format support',
                description: 'Accept resumes in PDF, DOCX, and other formats with industry-leading parsing accuracy.'
              }
            ].map((feature, index) => (
              <div key={index} className="group">
                <div className="mb-4 text-[#6b5e52] group-hover:text-[#2b1f13] transition-colors">
                  {feature.icon}
                </div>
                <h3 className="text-[17px] font-[550] text-[#2b1f13] mb-2">
                  {feature.title}
                </h3>
                <p className="text-[15px] text-[#6b5e52] leading-relaxed">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-24 px-6 border-t border-[#e8e5e1] bg-[#f8f6f3]">
        <div className="max-w-7xl mx-auto">
          <div className="max-w-2xl mb-16">
            <div className="text-[13px] text-[#9b8f7e] mb-4 font-medium">PROCESS</div>
            <h2 className="text-[40px] font-[550] text-[#2b1f13] leading-tight tracking-[-0.01em]">
              Start hiring in minutes
            </h2>
          </div>

          <div className="grid md:grid-cols-4 gap-12">
            {[
              {
                step: '1',
                title: 'Create account',
                description: 'Register as a recruiter and get approved within 24 hours.'
              },
              {
                step: '2',
                title: 'Define requirements',
                description: 'Specify skills, qualifications, and role expectations.'
              },
              {
                step: '3',
                title: 'Upload resumes',
                description: 'Bulk upload in any format. AI handles the parsing.'
              },
              {
                step: '4',
                title: 'Review candidates',
                description: 'Get ranked results with detailed insights instantly.'
              }
            ].map((item, index) => (
              <div key={index}>
                <div className="w-10 h-10 rounded-full border-2 border-[#2b1f13] flex items-center justify-center mb-6">
                  <span className="text-[15px] font-[550] text-[#2b1f13]">{item.step}</span>
                </div>
                <h3 className="text-[17px] font-[550] text-[#2b1f13] mb-2">
                  {item.title}
                </h3>
                <p className="text-[15px] text-[#6b5e52] leading-relaxed">
                  {item.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Security */}
      <section id="security" className="py-24 px-6 border-t border-[#e8e5e1]">
        <div className="max-w-7xl mx-auto">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <div>
              <div className="text-[13px] text-[#9b8f7e] mb-4 font-medium">SECURITY</div>
              <h2 className="text-[40px] font-[550] text-[#2b1f13] leading-tight tracking-[-0.01em] mb-6">
                Enterprise-grade protection
              </h2>
              <p className="text-[17px] text-[#6b5e52] leading-relaxed mb-8">
                Your data and candidate information are protected with bank-level encryption 
                and compliance standards. Security is foundational, not an afterthought.
              </p>
              
              <div className="space-y-4">
                {[
                  { icon: <FiLock />, text: 'End-to-end encryption' },
                  { icon: <FiShield />, text: 'GDPR & SOC 2 compliant' },
                  { icon: <FiCheckCircle />, text: 'Regular security audits' },
                  { icon: <FiClock />, text: '99.9% uptime SLA' }
                ].map((item, index) => (
                  <div key={index} className="flex items-center gap-3">
                    <div className="text-[#6b5e52]">{item.icon}</div>
                    <span className="text-[15px] text-[#2b1f13]">{item.text}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="border border-[#e8e5e1] rounded-2xl bg-white p-8">
              <div className="space-y-4 font-mono text-[13px]">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                  <span className="text-emerald-600">SSL/TLS: Active</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                  <span className="text-emerald-600">2FA: Enabled</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                  <span className="text-emerald-600">Backups: Automated</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                  <span className="text-emerald-600">RBAC: Enforced</span>
                </div>
                <div className="border-t border-[#e8e5e1] my-4"></div>
                <div className="text-[#6b5e52]">→ All systems operational</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24 px-6 border-t border-[#e8e5e1] bg-[#2b1f13]">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="text-[48px] font-[550] text-[#f4ebdd] leading-tight tracking-[-0.01em] mb-6">
            Ready to transform your
            <br />
            recruitment process?
          </h2>
          <p className="text-[17px] text-[#b8afa3] mb-8 leading-relaxed">
            Join hundreds of recruiters who are already hiring smarter with AI.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link 
              to="/recruiter/register"
              className="inline-flex items-center justify-center gap-2 bg-[#f4ebdd] text-[#2b1f13] px-6 py-3.5 rounded-lg hover:bg-white transition-all text-[15px] font-medium"
            >
              Start for free
              <FiArrowRight size={18} />
            </Link>
            <Link 
              to="/recruiter/login"
              className="inline-flex items-center justify-center gap-2 border-2 border-[#4a3f2f] text-[#f4ebdd] px-6 py-3.5 rounded-lg hover:border-[#6b5e52] transition-all text-[15px] font-medium"
            >
              Sign in
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-[#e8e5e1] py-12 px-6 bg-[#fcfbfa]">
        <div className="max-w-7xl mx-auto">
          <div className="grid md:grid-cols-4 gap-12 mb-12">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <div className="w-8 h-8 bg-[#2b1f13] rounded-lg flex items-center justify-center">
                  <FiLayers className="text-[#f4ebdd]" size={18} />
                </div>
                <span className="text-[17px] font-medium text-[#2b1f13]">RecruitAI</span>
              </div>
              <p className="text-[14px] text-[#6b5e52] leading-relaxed">
                AI-powered recruitment screening and candidate ranking.
              </p>
            </div>
            
            <div>
              <h4 className="text-[13px] font-medium text-[#2b1f13] mb-4">Product</h4>
              <ul className="space-y-2 text-[14px] text-[#6b5e52]">
                <li><a href="#features" className="hover:text-[#2b1f13] transition-colors">Features</a></li>
                <li><a href="#" className="hover:text-[#2b1f13] transition-colors">Pricing</a></li>
                <li><a href="#security" className="hover:text-[#2b1f13] transition-colors">Security</a></li>
              </ul>
            </div>
            
            <div>
              <h4 className="text-[13px] font-medium text-[#2b1f13] mb-4">Company</h4>
              <ul className="space-y-2 text-[14px] text-[#6b5e52]">
                <li><a href="#" className="hover:text-[#2b1f13] transition-colors">About</a></li>
                <li><a href="#" className="hover:text-[#2b1f13] transition-colors">Blog</a></li>
                <li><a href="#" className="hover:text-[#2b1f13] transition-colors">Contact</a></li>
              </ul>
            </div>
            
            <div>
              <h4 className="text-[13px] font-medium text-[#2b1f13] mb-4">Support</h4>
              <ul className="space-y-2 text-[14px] text-[#6b5e52]">
                <li><a href="#" className="hover:text-[#2b1f13] transition-colors">Help center</a></li>
                <li><Link to="/admin/login" className="hover:text-[#2b1f13] transition-colors">Admin portal</Link></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-[#e8e5e1] pt-8 text-center">
            <p className="text-[13px] text-[#9b8f7e]">
              © 2026 RecruitAI. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
