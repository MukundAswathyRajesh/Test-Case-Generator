export const TC_TYPES = {
    functional:{
      icon: 'fas fa-wrench',
      name: 'Functionality Test Case',
      description: 'Normal functionality test case',
	  value:'functional',
	  welcomeText:'Hello! I\'m MC Test case Assistant. Please provide your Acceptance criteria to generate test scenarios.'
    },
    // ui:{
    //   icon: 'fas fa-paint-brush',
    //   name: 'UI Test Case',
    //   description: 'MobiControl WebConsole UI test cases. (Coming Soon)',
	  // value:'ui',
	  // welcomeText:'Hello! I\'m MC UI Test Case Assistant. Please provide your UI specifications and Figma File to generate test scenarios.'
    // },
    api:{
      icon: 'fas fa-code',
      name: 'API Test Case',
      description: 'Test cases for API endpoints.',
	  value:'api',
	  welcomeText:'Hello! I\'m MC API Scenario Assistant. Please provide your API specifications to generate test scenarios.'
    },

    generator: {
    icon: 'fas fa-gears',
    name: 'Test Case Generator',
    description: 'Generate complete test cases from requirements or prompts.',
    value: 'generator',
    welcomeText: "Hello! I'm SOTI MobiControl Test Case Generator. I would require a few details from you which will help me and my agents assist you better."
  }
  };