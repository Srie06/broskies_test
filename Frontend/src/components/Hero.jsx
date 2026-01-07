import { curve, heroBackground, robot } from "../assets";
import Button from "./Button";
import Section from "./Section";
import { BackgroundCircles, BottomLine, Gradient } from "./design/Hero";
import { heroIcons } from "../constants";
import { ScrollParallax } from "react-just-parallax";
import { useRef } from "react";
import Notification from "./Notification";
import CompanyLogos from "./CompanyLogos";
import ResumeSlider from "./ResumeSlider";

const Hero = () => {
  const parallaxRef = useRef(null);

  return (
    <Section
      className="pt-[12rem] -mt-[5.25rem]"
      crosses
      crossesOffset="lg:translate-y-[5.25rem]"
      customPaddings
      id="hero"
    >
      <div className="container relative" ref={parallaxRef}>
        <div className="relative z-1 max-w-[62rem] mx-auto text-center mb-[3.875rem] md:mb-20 lg:mb-[6.25rem] px-2 sm:px-0">
          <h1 className="text-[1.75rem] leading-[2.25rem] sm:text-[2rem] sm:leading-[2.5rem] md:text-[2.75rem] md:leading-[3.75rem] lg:text-[3.25rem] lg:leading-[4.0625rem] xl:text-[3.75rem] xl:leading-[4.5rem] font-semibold mb-6 break-words hyphens-auto">
            Code.Score.GET HIRED {` `}
            <span className="inline-block relative">
              with BroskiesHub{" "}
              <img
                src={curve}
                className="absolute top-full left-0 w-full xl:-mt-2"
                width={624}
                height={28}
                alt="Curve"
              />
            </span>
          </h1>
          <p className="body-1 max-w-3xl mx-auto mb-6 text-n-2 lg:mb-8">
            Our AI-powered platform analyzes GitHub repositories using advanced C.O.D.E scoring 
            to provide comprehensive developer evaluations beyond traditional resumes.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <Button href="/scan" white>
              Scan Repositories
            </Button>
            <Button href="/resume-demo" className="border border-n-1/10 text-n-1 hover:text-n-8">
              See Demo
            </Button>
          </div>
        </div>
        <div className="relative max-w-[16rem] mx-auto md:max-w-[20rem] lg:max-w-[24rem] xl:mb-24" style={{ minHeight: '14cm' }}>
          <div className="relative z-1 p-0.5 rounded-2xl bg-conic-gradient" style={{ 
            minHeight: '13cm',
            aspectRatio: '10/13', // Smaller, more compact ratio
            width: 'fit-content',
            margin: '0 auto'
          }}>
            <div className="relative bg-n-8 rounded-[1rem] w-full h-full" style={{ minHeight: '12.5cm' }}>
              <div className="h-[1.4rem] bg-n-10 rounded-t-[0.9rem]" />
              <div className="rounded-b-[0.9rem] overflow-hidden w-full h-full" style={{ 
                minHeight: '12cm',
                aspectRatio: '10/13' // Compact portrait ratio
              }}>
                {/* ResumeSlider positioned inside the container - Portrait orientation */}
                <div className="w-full h-full flex items-center justify-center p-2" style={{ minHeight: '12cm' }}>
                  <ResumeSlider className="flex-shrink-0" />
                </div>
                <ScrollParallax isAbsolutelyPositioned>
                  <ul className="hidden absolute -left-[16rem] top-[4rem] px-1 py-1 bg-n-9/40 backdrop-blur border border-n-1/10 rounded-2xl xl:flex">
                    {heroIcons.map((icon, index) => (
                      <li className="p-5" key={index}>
                        <img src={icon} width={24} height={25} alt={icon} />
                      </li>
                    ))}
                  </ul>
                </ScrollParallax>
                <ScrollParallax isAbsolutelyPositioned>
                  <Notification
                    className="hidden absolute -right-[16rem] top-[20rem] w-[18rem] xl:flex"
                    title="Code analysis"
                  />
                </ScrollParallax>
              </div>
            </div>
            <Gradient />
          </div>
          <div className="absolute -top-[30%] left-1/2 w-[180%] -translate-x-1/2 md:-top-[25%] md:w-[150%] lg:-top-[40%] lg:w-[120%]">
            <img
              src={heroBackground}
              className="w-full"
              width={1440}
              height={1800}
              alt="hero"
            />
          </div>
          <BackgroundCircles />
        </div>
        <CompanyLogos className="hidden relative z-10 mt-20 lg:block" />
      </div>
      <BottomLine />
    </Section>
  );
};

export default Hero;
