import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";
import { 
  User, 
  Phone, 
  Globe, 
  MapPin, 
  GraduationCap,
  Mail,
  Briefcase,
  ExternalLink,
  Save,
  Loader2,
  CheckCircle,
  AlertCircle,
  Linkedin,
  Github
} from "lucide-react";
import { useUser } from "../../contexts/UserContext";
import profileService from "../../services/profileService";

// Modern Input Component
const FormInput = ({ 
  label, 
  type = "text", 
  value, 
  onChange, 
  placeholder, 
  icon: Icon, 
  required = false,
  error = null 
}) => {
  return (
    <div className="space-y-2">
      <label className="block text-sm font-medium text-n-2">
        {label} {required && <span className="text-color-3">*</span>}
      </label>
      <div className="relative">
        {Icon && (
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <Icon className="h-5 w-5 text-n-4" />
          </div>
        )}
        <input
          type={type}
          value={value}
          onChange={onChange}
          placeholder={placeholder}
          className={`block w-full ${Icon ? 'pl-10' : 'pl-3'} pr-3 py-3 bg-n-7/50 border border-n-6/50 rounded-xl text-n-1 placeholder-n-4 focus:outline-none focus:ring-2 focus:ring-color-1 focus:border-transparent transition-all duration-200 backdrop-blur-sm ${
            error ? 'border-color-3 focus:ring-color-3' : ''
          }`}
          required={required}
        />
      </div>
      {error && (
        <p className="text-sm text-color-3 flex items-center gap-1">
          <AlertCircle className="w-4 h-4" />
          {error}
        </p>
      )}
    </div>
  );
};

// Modern Select Component
const FormSelect = ({ 
  label, 
  value, 
  onChange, 
  options, 
  icon: Icon, 
  required = false,
  error = null 
}) => {
  return (
    <div className="space-y-2">
      <label className="block text-sm font-medium text-n-2">
        {label} {required && <span className="text-color-3">*</span>}
      </label>
      <div className="relative">
        {Icon && (
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <Icon className="h-5 w-5 text-n-4" />
          </div>
        )}
        <select
          value={value}
          onChange={onChange}
          className={`block w-full ${Icon ? 'pl-10' : 'pl-3'} pr-8 py-3 bg-n-7/50 border border-n-6/50 rounded-xl text-n-1 focus:outline-none focus:ring-2 focus:ring-color-1 focus:border-transparent transition-all duration-200 backdrop-blur-sm appearance-none ${
            error ? 'border-color-3 focus:ring-color-3' : ''
          }`}
          required={required}
        >
          <option value="">Select {label.toLowerCase()}</option>
          {options.map((option) => (
            <option key={option.value} value={option.value} className="bg-n-7 text-n-1">
              {option.label}
            </option>
          ))}
        </select>
        <div className="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
          <svg className="h-5 w-5 text-n-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </div>
      </div>
      {error && (
        <p className="text-sm text-color-3 flex items-center gap-1">
          <AlertCircle className="w-4 h-4" />
          {error}
        </p>
      )}
    </div>
  );
};

// Availability Selection Component
const AvailabilitySelector = ({ value, onChange, error = null }) => {
  const options = [
    { id: 'ready_to_work', label: 'Ready to Work', description: 'Available for immediate opportunities', color: 'color-4' },
    { id: 'open_to_offers', label: 'Open to Offers', description: 'Considering new opportunities', color: 'color-2' },
    { id: 'unavailable', label: 'Unavailable', description: 'Not looking for opportunities right now', color: 'color-3' }
  ];

  return (
    <div className="space-y-2">
      <label className="block text-sm font-medium text-n-2">
        Job Availability <span className="text-color-3">*</span>
      </label>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {options.map((option) => (
          <motion.div
            key={option.id}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className={`relative cursor-pointer rounded-xl border-2 p-4 transition-all duration-200 ${
              value === option.id
                ? `border-${option.color} bg-${option.color}/10`
                : 'border-n-6/50 bg-n-7/30 hover:border-n-6'
            }`}
            onClick={() => onChange(option.id)}
          >
            <div className="flex items-center space-x-3">
              <div className={`w-4 h-4 rounded-full border-2 flex items-center justify-center ${
                value === option.id ? `border-${option.color}` : 'border-n-6'
              }`}>
                {value === option.id && (
                  <div className={`w-2 h-2 rounded-full bg-${option.color}`} />
                )}
              </div>
              <div>
                <p className="text-sm font-medium text-n-1">{option.label}</p>
                <p className="text-xs text-n-4">{option.description}</p>
              </div>
            </div>
          </motion.div>
        ))}
      </div>
      {error && (
        <p className="text-sm text-color-3 flex items-center gap-1">
          <AlertCircle className="w-4 h-4" />
          {error}
        </p>
      )}
    </div>
  );
};

// Social Links Component
const SocialLinksSection = ({ links, onChange }) => {
  const socialPlatforms = [
    { key: 'linkedin', label: 'LinkedIn', icon: Linkedin, placeholder: 'https://linkedin.com/in/username' },
    { key: 'github', label: 'GitHub', icon: Github, placeholder: 'https://github.com/username' },
    { key: 'leetcode', label: 'LeetCode', icon: ExternalLink, placeholder: 'https://leetcode.com/username' },
    { key: 'medium', label: 'Medium', icon: ExternalLink, placeholder: 'https://medium.com/@username' },
    { key: 'reddit', label: 'Reddit', icon: ExternalLink, placeholder: 'https://reddit.com/u/username' },
    { key: 'stackoverflow', label: 'Stack Overflow', icon: ExternalLink, placeholder: 'https://stackoverflow.com/users/id/username' }
  ];

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-n-1 flex items-center gap-2">
        <ExternalLink className="w-5 h-5 text-color-1" />
        Social Links
        <span className="text-sm font-normal text-n-4">(Optional)</span>
      </h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {socialPlatforms.map((platform) => (
          <FormInput
            key={platform.key}
            label={platform.label}
            type="url"
            value={links[platform.key] || ''}
            onChange={(e) => onChange({ ...links, [platform.key]: e.target.value })}
            placeholder={platform.placeholder}
            icon={platform.icon}
          />
        ))}
      </div>
    </div>
  );
};

const ProfilePage = () => {
  const { user, updateUser } = useUser();
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [isInitialLoading, setIsInitialLoading] = useState(true);
  const [isSaved, setIsSaved] = useState(false);
  const [isEditMode, setIsEditMode] = useState(false);
  const [errors, setErrors] = useState({});

  // Form state
  const [formData, setFormData] = useState({
    fullName: '',
    mobileNumber: '',
    state: '',
    country: '',
    cityDistrict: '',
    university: '',
    email: '',
    availability: '',
    socialLinks: {}
  });

  // Load existing user data from backend
  useEffect(() => {
    const loadUserProfile = async () => {
      if (user?.username) {
        try {
          setIsInitialLoading(true);
          
          // Try to fetch existing profile from backend
          const profileData = await profileService.getProfile(user.username);
          setFormData(profileData);
          
          // Check if profile is already completed (edit mode)
          const isComplete = profileData.fullName && 
                           profileData.university && 
                           profileData.cityDistrict && 
                           profileData.state && 
                           profileData.country;
          setIsEditMode(isComplete);
          
        } catch (error) {
          console.warn('Could not load existing profile, using defaults:', error);
          
          // Fallback to user context data if available
          if (user) {
            setFormData({
              fullName: user.fullName || user.name || '',
              mobileNumber: user.mobileNumber || '',
              state: user.state || '',
              country: user.country || '',
              cityDistrict: user.cityDistrict || user.location || '',
              university: user.university || '',
              email: user.email || '',
              availability: user.availability || '',
              socialLinks: user.socialLinks || {}
            });
          }
        } finally {
          setIsInitialLoading(false);
        }
      } else {
        setIsInitialLoading(false);
      }
    };

    loadUserProfile();
  }, [user]);

  // Country options (sample - you can expand this)
  const countryOptions = [
    { value: 'US', label: 'United States' },
    { value: 'IN', label: 'India' },
    { value: 'UK', label: 'United Kingdom' },
    { value: 'CA', label: 'Canada' },
    { value: 'AU', label: 'Australia' },
    { value: 'DE', label: 'Germany' },
    { value: 'FR', label: 'France' },
    { value: 'JP', label: 'Japan' },
    { value: 'SG', label: 'Singapore' },
    { value: 'AE', label: 'United Arab Emirates' }
  ];

  // Validation
  const validateForm = () => {
    const newErrors = {};

    if (!formData.fullName.trim()) {
      newErrors.fullName = 'Full name is required';
    }

    if (!formData.mobileNumber.trim()) {
      newErrors.mobileNumber = 'Mobile number is required';
    } else if (!/^\+?[\d\s-()]+$/.test(formData.mobileNumber)) {
      newErrors.mobileNumber = 'Please enter a valid mobile number';
    }

    if (!formData.state.trim()) {
      newErrors.state = 'State is required';
    }

    if (!formData.country) {
      newErrors.country = 'Country is required';
    }

    if (!formData.cityDistrict.trim()) {
      newErrors.cityDistrict = 'City/District is required';
    }

    if (!formData.university.trim()) {
      newErrors.university = 'University is required';
    }

    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email address';
    }

    if (!formData.availability) {
      newErrors.availability = 'Please select your job availability';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    if (!user?.username) {
      setErrors({ submit: 'User not found. Please log in again.' });
      return;
    }

    setIsLoading(true);
    setErrors({});

    try {
      // Update profile via API
      await profileService.updateProfile(user.username, formData);
      
      // Update user context with new data
      await updateUser(formData);
      
      // Show success state briefly
      setIsSaved(true);
      
      // Check if this was initial profile completion (not edit mode)
      const wasInitialCompletion = !isEditMode;
      
      // Redirect to rankings after successful save
      setTimeout(() => {
        if (wasInitialCompletion) {
          // For initial completion, redirect to rankings to show the newly unlocked features
          navigate('/dashboard/ranks');
        } else {
          // For profile edits, just reset the saved state and stay on profile page
          setIsSaved(false);
        }
      }, 1500); // Show success message for 1.5 seconds before redirect
      
    } catch (error) {
      console.error('Error saving profile:', error);
      setErrors({ 
        submit: error.message || 'Failed to save profile. Please try again.' 
      });
    } finally {
      setIsLoading(false);
    }
  };

  // Show loading state while fetching initial data
  if (isInitialLoading) {
    return (
      <div className="min-h-screen bg-n-8 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin text-color-1 mx-auto mb-4" />
          <p className="text-n-3">Loading your profile...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-n-8 overflow-hidden">
      {/* Background decorative elements */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-color-1/5 via-transparent to-color-4/5 opacity-30" />
        <div className="absolute top-1/3 right-1/4 w-32 h-32 bg-gradient-to-r from-color-2/20 to-color-3/20 rounded-full blur-xl animate-pulse" />
        <div className="absolute bottom-1/3 left-1/4 w-24 h-24 bg-gradient-to-r from-color-5/20 to-color-6/20 rounded-full blur-xl animate-pulse delay-1000" />
      </div>

      <div className="container mx-auto px-4 py-8 max-w-4xl relative z-10">
        {/* Header */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-8"
        >
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-color-1 to-color-2 rounded-full mb-6 shadow-lg">
            <User className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-4xl font-bold text-n-1 mb-2">
            {isEditMode ? 'Edit Your Profile' : 'Complete Your Profile'}
          </h1>
          <p className="text-n-3">
            {isEditMode 
              ? 'Update your professional information and preferences' 
              : 'Help recruiters find you by completing your professional profile'
            }
          </p>
        </motion.div>

        {/* Profile Form */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-n-7/50 backdrop-blur-lg rounded-2xl border border-n-6/50 shadow-xl p-6 md:p-8"
        >
          <form onSubmit={handleSubmit} className="space-y-8">
            {/* Basic Information */}
            <div className="space-y-6">
              <h2 className="text-xl font-semibold text-n-1 flex items-center gap-2 border-b border-n-6/50 pb-2">
                <User className="w-5 h-5 text-color-1" />
                Basic Information
              </h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <FormInput
                  label="Full Name"
                  value={formData.fullName}
                  onChange={(e) => setFormData({ ...formData, fullName: e.target.value })}
                  placeholder="Enter your full name"
                  icon={User}
                  required
                  error={errors.fullName}
                />
                
                <FormInput
                  label="Mobile Number"
                  type="tel"
                  value={formData.mobileNumber}
                  onChange={(e) => setFormData({ ...formData, mobileNumber: e.target.value })}
                  placeholder="+1 (555) 123-4567"
                  icon={Phone}
                  required
                  error={errors.mobileNumber}
                />
                
                <FormInput
                  label="State"
                  value={formData.state}
                  onChange={(e) => setFormData({ ...formData, state: e.target.value })}
                  placeholder="e.g., California, Tamil Nadu, New York"
                  icon={MapPin}
                  required
                  error={errors.state}
                />
                
                <FormSelect
                  label="Country"
                  value={formData.country}
                  onChange={(e) => setFormData({ ...formData, country: e.target.value })}
                  options={countryOptions}
                  icon={Globe}
                  required
                  error={errors.country}
                />
                
                <FormInput
                  label="City/District"
                  value={formData.cityDistrict}
                  onChange={(e) => setFormData({ ...formData, cityDistrict: e.target.value })}
                  placeholder="e.g., San Francisco, Mumbai, London"
                  icon={MapPin}
                  required
                  error={errors.cityDistrict}
                />
                
                <FormInput
                  label="University"
                  value={formData.university}
                  onChange={(e) => setFormData({ ...formData, university: e.target.value })}
                  placeholder="e.g., Stanford University, IIT Delhi"
                  icon={GraduationCap}
                  required
                  error={errors.university}
                />
              </div>
              
              <FormInput
                label="Email Address"
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                placeholder="your.email@example.com"
                icon={Mail}
                required
                error={errors.email}
              />
            </div>

            {/* Job Availability */}
            <div className="space-y-6">
              <h2 className="text-xl font-semibold text-n-1 flex items-center gap-2 border-b border-n-6/50 pb-2">
                <Briefcase className="w-5 h-5 text-color-1" />
                Job Availability
              </h2>
              
              <AvailabilitySelector
                value={formData.availability}
                onChange={(value) => setFormData({ ...formData, availability: value })}
                error={errors.availability}
              />
            </div>

            {/* Social Links */}
            <div className="space-y-6">
              <SocialLinksSection
                links={formData.socialLinks}
                onChange={(links) => setFormData({ ...formData, socialLinks: links })}
              />
            </div>

            {/* Submit Button */}
            <div className="flex flex-col sm:flex-row gap-4 pt-6 border-t border-n-6/50">
              {errors.submit && (
                <div className="flex items-center gap-2 text-color-3 text-sm">
                  <AlertCircle className="w-4 h-4" />
                  {errors.submit}
                </div>
              )}
              
              <div className="flex-1" />
              
              <motion.button
                type="submit"
                disabled={isLoading}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                className={`px-8 py-3 rounded-xl font-medium transition-all duration-200 flex items-center gap-2 ${
                  isSaved
                    ? 'bg-color-4 text-white'
                    : 'bg-gradient-to-r from-color-1 to-color-2 text-white hover:from-color-1/80 hover:to-color-2/80'
                } disabled:opacity-50 disabled:cursor-not-allowed shadow-lg`}
              >
                {isLoading ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    {isEditMode ? 'Updating...' : 'Saving...'}
                  </>
                ) : isSaved ? (
                  <>
                    <CheckCircle className="w-5 h-5" />
                    {isEditMode ? 'Updated!' : 'Saved! Redirecting...'}
                  </>
                ) : (
                  <>
                    <Save className="w-5 h-5" />
                    {isEditMode ? 'Update Profile' : 'Save Profile'}
                  </>
                )}
              </motion.button>
            </div>
          </form>
        </motion.div>
      </div>
    </div>
  );
};

export default ProfilePage;