// Driver: solve a pipe network and write the tube fluxes.
//
//   main [input file] [output csv]
//
// Defaults: data/pipedata.txt (the assignment's example network) and fluxes.csv in the current folder.
// The input format is described in the README.

#include <exception>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

#include "PipeNetwork.hpp"

#ifndef PIPENETWORK_DATA_DIR
#define PIPENETWORK_DATA_DIR "data"
#endif

int main(int argc, char** argv)
{
	const std::string input = argc > 1 ? argv[1] : std::string(PIPENETWORK_DATA_DIR) + "/pipedata.txt";
	const std::string output = argc > 2 ? argv[2] : "fluxes.csv";

	try
	{
		std::cout << "Input: " << input << "\n\n";

		cie::pipenetwork::PipeNetwork network(input, true);   // verbose: print B, Q, h and q
		std::vector<double> q = network.computeFluxes();

		std::ofstream csv(output);
		csv << "tube,flux_m3_per_s\n" << std::setprecision(12);
		for (std::size_t i = 0; i < q.size(); ++i)
		{
			csv << i << "," << q[i] << "\n";
		}
		std::cout << "\n\nFluxes written to " << output << std::endl;
	}
	catch (const std::exception& e)
	{
		std::cerr << "Error: " << e.what() << std::endl;
		return 1;
	}
	return 0;
}
