import { useLocation, Link } from "react-router-dom";
import { broskies } from "../assets";
import { navigation } from "../constants";
import Button from "./Button";

const Header = () => {
  const location = useLocation();

  // Additional navigation items for other pages
  const additionalNavItems = [
    {
      id: "scan",
      title: "Scan",
      url: "/scan",
      showOnPages: ["/scan", "/scanning", "/dashboard", "/rankings"]
    },
    {
      id: "dashboard",
      title: "Dashboard", 
      url: "/dashboard",
      showOnPages: ["/scan", "/scanning", "/dashboard", "/rankings"]
    },
    {
      id: "rankings", 
      title: "Rankings",
      url: "/rankings",
      showOnPages: ["/scan", "/scanning", "/dashboard", "/rankings"]
    }
  ];

  const shouldShowAdditionalNav = additionalNavItems.some(item => 
    item.showOnPages.includes(location.pathname)
  );

  return (
    <div
      className="fixed top-0 left-0 w-full z-50 border-b border-n-6 bg-n-8/90 backdrop-blur-sm"
    >
      <div className="flex items-center px-5 lg:px-7.5 xl:px-10 max-lg:py-4">
        <Link className="block w-[12rem] xl:mr-8" to="/">
          <img src={broskies} width={190} height={40} alt="BroskiesHub" />
        </Link>

        <nav className="flex mx-auto bg-transparent">
          <div className="relative z-2 flex flex-row items-center justify-center">
            {/* Show regular navigation on home page */}
            {location.pathname === "/" && navigation.map((item) => (
              <a
                key={item.id}
                href={item.url}
                className={`block relative font-code text-xs font-semibold text-n-1 transition-colors hover:text-color-1 ${
                  item.onlyMobile ? "hidden" : ""
                } px-6 py-6 md:py-8 -mr-0.25 ${
                  item.url === location.hash
                    ? "z-2 text-n-1"
                    : "text-n-1/50"
                } leading-5 hover:text-n-1 xl:px-12`}
              >
                {item.title}
              </a>
            ))}

            {/* Show additional navigation on other pages */}
            {shouldShowAdditionalNav && additionalNavItems.map((item) => (
              <Link
                key={item.id}
                to={item.url}
                className={`block relative font-code text-xs font-semibold text-n-1 transition-colors hover:text-color-1 px-6 py-6 md:py-8 -mr-0.25 ${
                  item.url === location.pathname
                    ? "z-2 text-n-1"
                    : "text-n-1/50"
                } leading-5 hover:text-n-1 xl:px-12`}
              >
                {item.title}
              </Link>
            ))}

            {/* Home link when not on home page */}
            {location.pathname !== "/" && (
              <Link
                to="/"
                className="block relative font-code text-xs font-semibold text-n-1 transition-colors hover:text-color-1 px-6 py-6 md:py-8 -mr-0.25 text-n-1/50 leading-5 hover:text-n-1 xl:px-12"
              >
                Home
              </Link>
            )}
          </div>
        </nav>

        <a
          href="#signup"
          className="button hidden mr-8 text-n-1/50 transition-colors hover:text-n-1 lg:block"
        >
          For Developers
        </a>
        <Button className="hidden lg:flex" href="#login">
          Hire Now
        </Button>
      </div>
    </div>
  );
};

export default Header;
