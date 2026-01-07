import { useState, useEffect } from 'react';
import { X, User, Building2, Globe, MapPin, Map, Github } from 'lucide-react';

const ProfileSetupModal = ({ 
  isOpen, 
  onClose, 
  onSuccess 
}) => {
  const [formData, setFormData] = useState({
    full_name: '',
    github_username: '',
    university: '',
    nationality: '',
    state: '',
    district: '',
    description: '',
  });

  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);
  const [submitSuccess, setSubmitSuccess] = useState(false);

  // Mock data for dropdowns (in real app, these would come from APIs)
  const universities = [
    'Stanford University', 'MIT', 'Harvard University', 'UC Berkeley',
    'Carnegie Mellon University', 'University of Washington', 'Caltech',
    'Princeton University', 'Yale University', 'Columbia University',
    'University of Illinois', 'Georgia Tech', 'University of Michigan',
    'Cornell University', 'Northwestern University'
  ];

  const countries = [
    'United States', 'Canada', 'United Kingdom', 'Germany', 'France',
    'India', 'China', 'Japan', 'Australia', 'Brazil', 'Netherlands',
    'Sweden', 'Switzerland', 'Singapore', 'South Korea'
  ];

  const statesByCountry = {
    'United States': [
      'California', 'New York', 'Texas', 'Florida', 'Washington',
      'Massachusetts', 'Illinois', 'Pennsylvania', 'Ohio', 'Georgia',
      'North Carolina', 'Virginia', 'Michigan', 'Colorado', 'Arizona'
    ],
    'Canada': [
      'Ontario', 'Quebec', 'British Columbia', 'Alberta', 'Manitoba',
      'Saskatchewan', 'Nova Scotia', 'New Brunswick', 'Newfoundland and Labrador'
    ],
    'India': [
      'Maharashtra', 'Karnataka', 'Tamil Nadu', 'Delhi', 'Gujarat',
      'Rajasthan', 'Uttar Pradesh', 'West Bengal', 'Andhra Pradesh', 'Kerala'
    ]
  };

  // Reset form when modal opens
  useEffect(() => {
    if (isOpen) {
      setFormData({
        full_name: '',
        github_username: '',
        university: '',
        nationality: '',
        state: '',
        district: '',
        description: '',
      });
      setErrors({});
      setSubmitError(null);
      setSubmitSuccess(false);
    }
  }, [isOpen]);

  const validateField = (name, value) => {
    switch (name) {
      case 'full_name':
        if (!value.trim()) return 'Full name is required';
        if (value.trim().length < 2) return 'Full name must be at least 2 characters';
        return undefined;

      case 'github_username':
        if (!value.trim()) return 'GitHub username is required';
        return undefined;
      
      case 'university':
        if (!value.trim()) return 'University is required';
        return undefined;
      
      case 'nationality':
        if (!value.trim()) return 'Nationality is required';
        return undefined;
      
      case 'state':
        if (!value.trim()) return 'State is required';
        return undefined;
      
      case 'district':
        if (!value.trim()) return 'District is required';
        return undefined;
      
      default:
        return undefined;
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    
    // Clear error for this field when user starts typing
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: undefined }));
    }
    
    // Clear submit error when user makes changes
    if (submitError) {
      setSubmitError(null);
    }

    // Reset state when country changes
    if (name === 'nationality') {
      setFormData(prev => ({ ...prev, state: '', district: '' }));
    }
  };

  const handleBlur = (e) => {
    const { name, value } = e.target;
    const error = validateField(name, value);
    if (error) {
      setErrors(prev => ({ ...prev, [name]: error }));
    }
  };

  const validateForm = () => {
    const newErrors = {};
    
    Object.keys(formData).forEach(key => {
      if (key !== 'description') {
        const error = validateField(key, formData[key] || '');
        if (error) {
          newErrors[key] = error;
        }
      }
    });

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setIsSubmitting(true);
    setSubmitError(null);

    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const profileData = {
        full_name: formData.full_name.trim(),
        github_username: formData.github_username.trim(),
        university: formData.university.trim(),
        nationality: formData.nationality.trim(),
        state: formData.state.trim(),
        district: formData.district.trim(),
        description: formData.description?.trim(),
      };

      setSubmitSuccess(true);
      
      // Call success callback if provided
      if (onSuccess) {
        onSuccess(profileData);
      }

      // Close modal after short delay to show success message
      setTimeout(() => {
        onClose();
      }, 1500);
    } catch (error) {
      console.error('Profile setup error:', error);
      setSubmitError('Failed to create profile. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleClose = () => {
    if (!isSubmitting) {
      onClose();
    }
  };

  if (!isOpen) return null;

  const availableStates = statesByCountry[formData.nationality] || [];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <div
        className="bg-white dark:bg-n-7/95 backdrop-blur-md rounded-xl shadow-2xl border border-gray-200 dark:border-n-6/50 max-w-2xl w-full max-h-[90vh] overflow-y-auto"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="sticky top-0 bg-white dark:bg-n-7/95 backdrop-blur-md border-b border-gray-200 dark:border-n-6/50 px-6 py-4 flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 dark:text-n-1">Complete Your Profile</h2>
            <p className="text-sm text-gray-600 dark:text-n-3 mt-1">
              Set up your profile to see how you rank among peers
            </p>
          </div>
          <button
            onClick={handleClose}
            disabled={isSubmitting}
            className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-n-6/50 transition-colors disabled:opacity-50"
            aria-label="Close modal"
          >
            <X className="h-5 w-5 text-gray-500 dark:text-n-3" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-6 space-y-6">
          {/* Full Name */}
          <div>
            <label htmlFor="full_name" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              <div className="flex items-center space-x-2">
                <User className="h-4 w-4" />
                <span>Full Name *</span>
              </div>
            </label>
            <input
              type="text"
              id="full_name"
              name="full_name"
              value={formData.full_name}
              onChange={handleInputChange}
              onBlur={handleBlur}
              disabled={isSubmitting}
              className={`w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white ${
                errors.full_name 
                  ? 'border-red-300 dark:border-red-600' 
                  : 'border-gray-300 dark:border-gray-600'
              } focus:ring-2 focus:ring-blue-500 focus:border-transparent`}
              placeholder="Enter your full name"
            />
            {errors.full_name && (
              <p className="mt-1 text-sm text-red-600 dark:text-red-400">{errors.full_name}</p>
            )}
          </div>

          {/* GitHub Username */}
          <div>
            <label htmlFor="github_username" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              <div className="flex items-center space-x-2">
                <Github className="h-4 w-4" />
                <span>GitHub Username *</span>
              </div>
            </label>
            <input
              type="text"
              id="github_username"
              name="github_username"
              value={formData.github_username}
              onChange={handleInputChange}
              onBlur={handleBlur}
              disabled={isSubmitting}
              className={`w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white ${
                errors.github_username 
                  ? 'border-red-300 dark:border-red-600' 
                  : 'border-gray-300 dark:border-gray-600'
              } focus:ring-2 focus:ring-blue-500 focus:border-transparent`}
              placeholder="Enter your GitHub username"
            />
            {errors.github_username && (
              <p className="mt-1 text-sm text-red-600 dark:text-red-400">{errors.github_username}</p>
            )}
          </div>

          {/* University */}
          <div>
            <label htmlFor="university" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              <div className="flex items-center space-x-2">
                <Building2 className="h-4 w-4" />
                <span>University *</span>
              </div>
            </label>
            <select
              id="university"
              name="university"
              value={formData.university}
              onChange={handleInputChange}
              onBlur={handleBlur}
              disabled={isSubmitting}
              className={`w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white ${
                errors.university 
                  ? 'border-red-300 dark:border-red-600' 
                  : 'border-gray-300 dark:border-gray-600'
              } focus:ring-2 focus:ring-blue-500 focus:border-transparent`}
            >
              <option value="">Select your university</option>
              {universities.map((uni, index) => (
                <option key={index} value={uni}>
                  {uni}
                </option>
              ))}
            </select>
            {errors.university && (
              <p className="mt-1 text-sm text-red-600 dark:text-red-400">{errors.university}</p>
            )}
          </div>

          {/* Nationality */}
          <div>
            <label htmlFor="nationality" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              <div className="flex items-center space-x-2">
                <Globe className="h-4 w-4" />
                <span>Nationality *</span>
              </div>
            </label>
            <select
              id="nationality"
              name="nationality"
              value={formData.nationality}
              onChange={handleInputChange}
              onBlur={handleBlur}
              disabled={isSubmitting}
              className={`w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white ${
                errors.nationality 
                  ? 'border-red-300 dark:border-red-600' 
                  : 'border-gray-300 dark:border-gray-600'
              } focus:ring-2 focus:ring-blue-500 focus:border-transparent`}
            >
              <option value="">Select your country</option>
              {countries.map((country, index) => (
                <option key={index} value={country}>
                  {country}
                </option>
              ))}
            </select>
            {errors.nationality && (
              <p className="mt-1 text-sm text-red-600 dark:text-red-400">{errors.nationality}</p>
            )}
          </div>

          {/* State */}
          <div>
            <label htmlFor="state" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              <div className="flex items-center space-x-2">
                <MapPin className="h-4 w-4" />
                <span>State *</span>
              </div>
            </label>
            {availableStates.length > 0 ? (
              <select
                id="state"
                name="state"
                value={formData.state}
                onChange={handleInputChange}
                onBlur={handleBlur}
                disabled={isSubmitting}
                className={`w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white ${
                  errors.state 
                    ? 'border-red-300 dark:border-red-600' 
                    : 'border-gray-300 dark:border-gray-600'
                } focus:ring-2 focus:ring-blue-500 focus:border-transparent`}
              >
                <option value="">Select your state</option>
                {availableStates.map((state, index) => (
                  <option key={index} value={state}>
                    {state}
                  </option>
                ))}
              </select>
            ) : (
              <input
                type="text"
                id="state"
                name="state"
                value={formData.state}
                onChange={handleInputChange}
                onBlur={handleBlur}
                disabled={isSubmitting || !formData.nationality}
                className={`w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white ${
                  errors.state 
                    ? 'border-red-300 dark:border-red-600' 
                    : 'border-gray-300 dark:border-gray-600'
                } focus:ring-2 focus:ring-blue-500 focus:border-transparent`}
                placeholder={formData.nationality ? "Enter your state" : "Select country first"}
              />
            )}
            {errors.state && (
              <p className="mt-1 text-sm text-red-600 dark:text-red-400">{errors.state}</p>
            )}
          </div>

          {/* District */}
          <div>
            <label htmlFor="district" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              <div className="flex items-center space-x-2">
                <Map className="h-4 w-4" />
                <span>District *</span>
              </div>
            </label>
            <input
              type="text"
              id="district"
              name="district"
              value={formData.district}
              onChange={handleInputChange}
              onBlur={handleBlur}
              disabled={isSubmitting}
              className={`w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white ${
                errors.district 
                  ? 'border-red-300 dark:border-red-600' 
                  : 'border-gray-300 dark:border-gray-600'
              } focus:ring-2 focus:ring-blue-500 focus:border-transparent`}
              placeholder="Enter your district"
            />
            {errors.district && (
              <p className="mt-1 text-sm text-red-600 dark:text-red-400">{errors.district}</p>
            )}
          </div>

          {/* Description (Optional) */}
          <div>
            <label htmlFor="description" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Description (Optional)
            </label>
            <textarea
              id="description"
              name="description"
              value={formData.description}
              onChange={handleInputChange}
              disabled={isSubmitting}
              rows={3}
              className="w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white border-gray-300 dark:border-gray-600 focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
              placeholder="Tell us about yourself (optional)"
            />
          </div>

          {/* Error Message */}
          {submitError && (
            <div className="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
              <p className="text-sm text-red-600 dark:text-red-400">{submitError}</p>
            </div>
          )}

          {/* Success Message */}
          {submitSuccess && (
            <div className="p-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg">
              <p className="text-sm text-green-600 dark:text-green-400">Profile created successfully!</p>
            </div>
          )}

          {/* Actions */}
          <div className="flex items-center justify-end space-x-3 pt-4 border-t border-gray-200 dark:border-gray-700">
            <button
              type="button"
              onClick={handleClose}
              disabled={isSubmitting}
              className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-600 transition-colors disabled:opacity-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className="px-4 py-2 text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 rounded-lg transition-colors"
            >
              {isSubmitting ? 'Creating Profile...' : 'Create Profile'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ProfileSetupModal;