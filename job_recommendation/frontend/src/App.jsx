import { useState } from 'react'
import axios from 'axios'
import { Upload, Search, Briefcase, MapPin, Star, CheckCircle, XCircle, ExternalLink, Loader2 } from 'lucide-react'

const API_URL = 'http://localhost:8000'

function App() {
  const [step, setStep] = useState(1)
  const [loading, setLoading] = useState(false)
  const [resumeText, setResumeText] = useState('')
  const [skills, setSkills] = useState(null)
  const [preferences, setPreferences] = useState('')
  const [selectedRoles, setSelectedRoles] = useState([])
  const [selectedLocations, setSelectedLocations] = useState([])
  const [selectedSeniority, setSelectedSeniority] = useState([])
  const [experience, setExperience] = useState(2)
  const [jobs, setJobs] = useState([])

  const roles = ['Software Engineer', 'Data Scientist', 'ML Engineer', 'Backend Engineer', 'Frontend Engineer']
  const locations = ['Bangalore', 'Pune', 'Hyderabad', 'Mumbai', 'Remote']
  const seniorityLevels = ['junior', 'mid', 'senior', 'lead']

  const handleFileUpload = async (e) => {
    const file = e.target.files[0]
    if (!file) return

    setLoading(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await axios.post(`${API_URL}/api/parse-resume`, formData)
      setResumeText(response.data.resume_text)
      setSkills(response.data.skills)
      
      // Auto-set seniority and experience from extracted skills
      if (response.data.skills?.seniority) {
        setSelectedSeniority([response.data.skills.seniority])
      }
      if (response.data.skills?.years_experience) {
        setExperience(response.data.skills.years_experience)
      }
      
      setStep(2)
    } catch (error) {
      console.error('Error parsing resume:', error)
      alert('Error parsing resume. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleFindJobs = async () => {
    setLoading(true)
    try {
      const response = await axios.post(`${API_URL}/api/find-jobs`, {
        resume_text: resumeText,
        roles: selectedRoles,
        locations: selectedLocations,
        seniority: selectedSeniority,
        experience_years: experience,
        skills: skills ? [...(skills.core_skills || []), ...(skills.frameworks || []), ...(skills.tools || [])] : [],
        preference_description: preferences
      })
      setJobs(response.data.jobs)
      setStep(3)
    } catch (error) {
      console.error('Error finding jobs:', error)
      alert('Error finding jobs. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const toggleSelection = (item, selected, setSelected) => {
    if (selected.includes(item)) {
      setSelected(selected.filter(i => i !== item))
    } else {
      setSelected([...selected, item])
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-6xl mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold text-indigo-600 flex items-center gap-2">
            <Briefcase className="w-7 h-7" />
            Job Recommendation System
          </h1>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-8">
        {/* Progress Steps */}
        <div className="flex items-center justify-center mb-8">
          {[1, 2, 3].map((s) => (
            <div key={s} className="flex items-center">
              <div className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold ${
                step >= s ? 'bg-indigo-600 text-white' : 'bg-gray-200 text-gray-500'
              }`}>
                {s}
              </div>
              {s < 3 && <div className={`w-20 h-1 ${step > s ? 'bg-indigo-600' : 'bg-gray-200'}`} />}
            </div>
          ))}
        </div>

        {/* Step 1: Upload Resume */}
        {step === 1 && (
          <div className="bg-white rounded-xl shadow-lg p-8 max-w-2xl mx-auto">
            <h2 className="text-xl font-semibold mb-6 text-center">Upload Your Resume</h2>
            <label className="flex flex-col items-center justify-center w-full h-48 border-2 border-dashed border-indigo-300 rounded-xl cursor-pointer hover:bg-indigo-50 transition">
              <Upload className="w-12 h-12 text-indigo-400 mb-3" />
              <span className="text-gray-600">Click to upload PDF resume</span>
              <input type="file" accept=".pdf" className="hidden" onChange={handleFileUpload} />
            </label>
            {loading && (
              <div className="flex items-center justify-center mt-4 text-indigo-600">
                <Loader2 className="w-5 h-5 animate-spin mr-2" />
                Parsing resume...
              </div>
            )}
          </div>
        )}

        {/* Step 2: Preferences */}
        {step === 2 && (
          <div className="bg-white rounded-xl shadow-lg p-8 max-w-3xl mx-auto">
            <h2 className="text-xl font-semibold mb-6">Set Your Preferences</h2>
            
            {/* Extracted Skills Display */}
            {skills && (
              <div className="mb-6 p-4 bg-green-50 rounded-lg">
                <h3 className="font-medium text-green-800 mb-2">Extracted from Resume:</h3>
                <div className="flex flex-wrap gap-2">
                  {[...(skills.core_skills || []), ...(skills.frameworks || []), ...(skills.tools || [])].slice(0, 10).map((skill, i) => (
                    <span key={i} className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm">
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Preferences Text */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Describe your ideal job (optional)
              </label>
              <textarea
                className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                rows={3}
                placeholder="e.g., I prefer working in a fast-paced startup environment..."
                value={preferences}
                onChange={(e) => setPreferences(e.target.value)}
              />
            </div>

            {/* Roles */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">Preferred Roles</label>
              <div className="flex flex-wrap gap-2">
                {roles.map((role) => (
                  <button
                    key={role}
                    onClick={() => toggleSelection(role, selectedRoles, setSelectedRoles)}
                    className={`px-4 py-2 rounded-full text-sm transition ${
                      selectedRoles.includes(role)
                        ? 'bg-indigo-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {role}
                  </button>
                ))}
              </div>
            </div>

            {/* Locations */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">Preferred Locations</label>
              <div className="flex flex-wrap gap-2">
                {locations.map((loc) => (
                  <button
                    key={loc}
                    onClick={() => toggleSelection(loc, selectedLocations, setSelectedLocations)}
                    className={`px-4 py-2 rounded-full text-sm transition ${
                      selectedLocations.includes(loc)
                        ? 'bg-indigo-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {loc}
                  </button>
                ))}
              </div>
            </div>

            {/* Seniority */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">Seniority Level</label>
              <div className="flex flex-wrap gap-2">
                {seniorityLevels.map((level) => (
                  <button
                    key={level}
                    onClick={() => toggleSelection(level, selectedSeniority, setSelectedSeniority)}
                    className={`px-4 py-2 rounded-full text-sm capitalize transition ${
                      selectedSeniority.includes(level)
                        ? 'bg-indigo-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {level}
                  </button>
                ))}
              </div>
            </div>

            {/* Experience */}
            <div className="mb-8">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Years of Experience: {experience}
              </label>
              <input
                type="range"
                min="0"
                max="15"
                value={experience}
                onChange={(e) => setExperience(parseInt(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-indigo-600"
              />
            </div>

            {/* Find Jobs Button */}
            <button
              onClick={handleFindJobs}
              disabled={loading}
              className="w-full py-3 bg-indigo-600 text-white rounded-lg font-semibold hover:bg-indigo-700 transition flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {loading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Finding Jobs...
                </>
              ) : (
                <>
                  <Search className="w-5 h-5" />
                  Find Matching Jobs
                </>
              )}
            </button>
          </div>
        )}

        {/* Step 3: Results */}
        {step === 3 && (
          <div>
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-semibold">Recommended Jobs ({jobs.length})</h2>
              <button
                onClick={() => setStep(2)}
                className="px-4 py-2 text-indigo-600 hover:bg-indigo-50 rounded-lg transition"
              >
                ← Back to Preferences
              </button>
            </div>

            <div className="space-y-4">
              {jobs.map((job, index) => (
                <div key={index} className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold text-gray-900">{job.title}</h3>
                      <p className="text-gray-600 flex items-center gap-1 mt-1">
                        <Briefcase className="w-4 h-4" />
                        {job.company}
                      </p>
                      <p className="text-gray-500 flex items-center gap-1 mt-1">
                        <MapPin className="w-4 h-4" />
                        {job.location}
                      </p>
                    </div>
                    <div className="text-right">
                      <div className="flex items-center gap-1 text-amber-500">
                        <Star className="w-5 h-5 fill-current" />
                        <span className="text-xl font-bold">{job.match_score}</span>
                        <span className="text-gray-400">/10</span>
                      </div>
                      {job.seniority && (
                        <span className="inline-block mt-2 px-3 py-1 bg-indigo-100 text-indigo-700 rounded-full text-sm capitalize">
                          {job.seniority}
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Skills */}
                  <div className="mt-4 space-y-3">
                    {job.matched_skills.length > 0 && (
                      <div>
                        <p className="text-sm font-medium text-green-700 flex items-center gap-1 mb-2">
                          <CheckCircle className="w-4 h-4" />
                          Your Matching Skills
                        </p>
                        <div className="flex flex-wrap gap-2">
                          {job.matched_skills.map((skill, i) => (
                            <span key={i} className="px-2 py-1 bg-green-100 text-green-700 rounded text-sm">
                              {skill}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {job.missing_skills.length > 0 && (
                      <div>
                        <p className="text-sm font-medium text-red-700 flex items-center gap-1 mb-2">
                          <XCircle className="w-4 h-4" />
                          Skills to Learn
                        </p>
                        <div className="flex flex-wrap gap-2">
                          {job.missing_skills.map((skill, i) => (
                            <span key={i} className="px-2 py-1 bg-red-100 text-red-700 rounded text-sm">
                              {skill}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Job Link */}
                  {job.url && (
                    <a
                      href={job.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="mt-4 inline-flex items-center gap-1 text-indigo-600 hover:text-indigo-800 font-medium"
                    >
                      View Job Posting
                      <ExternalLink className="w-4 h-4" />
                    </a>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
