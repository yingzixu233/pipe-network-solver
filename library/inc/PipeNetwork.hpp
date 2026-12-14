#pragma once
#include "Node.hpp"
#include "Tube.hpp"
#include <iostream>
#include <string>
#include <vector>

namespace cie
{
	namespace pipenetwork
	{
		class PipeNetwork
		{
		public:
			// verbose = true prints the input data, B, Q, h and q while solving
			explicit PipeNetwork(const std::string& filename, bool verbose = false);
			std::vector <double> computeFluxes() const;
			
		private:
			std::string filename_;  // stored by value: a reference member would dangle for temporaries
			bool verbose_;
		};

	}//namespace pipenetwork

}//namespace cie